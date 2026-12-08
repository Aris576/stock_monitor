import json
import time
import subprocess
from datetime import datetime, timedelta, timezone

US_CANDIDATE_POOL = [
    "AAPL", "MSFT", "NVDA", "GOOGL", "AMZN", "META", "TSLA",
    "AVGO", "AMD", "TSM", "MU",
    "JPM", "BRK-B", "COST", "WMT", "LLY",
    "SPY", "QQQ", "SOXX"
]

US_NAME_MAP = {
    "^GSPC": "S&P 500 指數",
    "^NDX": "Nasdaq 100 指數",
    "AAPL": "蘋果 Apple",
    "MSFT": "微軟 Microsoft",
    "NVDA": "輝達 NVIDIA",
    "GOOGL": "谷歌 Alphabet",
    "AMZN": "亞馬遜 Amazon",
    "META": "Meta 臉書",
    "TSLA": "特斯拉 Tesla",
    "AVGO": "博通 Broadcom",
    "AMD": "超微 AMD",
    "TSM": "台積電 ADR",
    "MU": "美光 Micron",
    "JPM": "摩根大通 JPMorgan",
    "BRK-B": "波克夏 Berkshire",
    "COST": "好市多 Costco",
    "WMT": "沃爾瑪 Walmart",
    "LLY": "禮來 Eli Lilly",
    "SPY": "標普500 ETF",
    "QQQ": "納斯達克100 ETF",
    "SOXX": "費城半導體 ETF"
}


def fetch_yahoo_fast(symbol: str, range_str: str = "2y"):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range={range_str}&interval=1d"
    cmd = [
        "curl", "-4", "-s", "-L",
        "--connect-timeout", "4",
        "--max-time", "8",
        "-H", "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        url
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        if res.returncode == 0 and res.stdout.strip():
            data = json.loads(res.stdout)
            result_list = data.get("chart", {}).get("result")
            if result_list:
                r = result_list[0]
                return r.get("meta", {}), r.get("timestamp", []), r["indicators"]["quote"][0]
    except Exception as e:
        print(f"⚠️ [{symbol}] 略過: {e}", flush=True)
    return {}, [], None


def get_accurate_daily_change(meta: dict, timestamps: list, closes: list, tz_offset_hours: int = -5):
    local_tz = timezone(timedelta(hours=tz_offset_hours))
    curr = round(float(meta.get("regularMarketPrice") or closes[-1]), 2)

    official_prev = meta.get("previousClose")
    prev = round(float(official_prev), 2) if official_prev else None

    if prev is None:
        mkt_ts = meta.get("regularMarketTime")
        latest_date = (
            datetime.fromtimestamp(mkt_ts, tz=local_tz).date()
            if mkt_ts else datetime.now(local_tz).date()
        )
        if timestamps and len(timestamps) == len(closes):
            for ts, c in zip(reversed(timestamps), reversed(closes)):
                bar_date = datetime.fromtimestamp(ts, tz=local_tz).date()
                if bar_date < latest_date:
                    prev = round(float(c), 2)
                    break

    if prev is None:
        prev = round(float(closes[-2] if len(closes) >= 2 else curr), 2)

    diff = round(curr - prev, 2)
    pct = round((diff / prev) * 100, 2) if prev else 0.0
    return curr, diff, pct


def calc_period_change(curr: float, closes: list, lookback_days: int):
    if len(closes) <= lookback_days:
        base = closes[0]
    else:
        base = closes[-(lookback_days + 1)]
    diff = round(curr - base, 2)
    pct = round((diff / base) * 100, 2) if base else 0.0
    return diff, pct


def calc_level_position(curr: float, highs: list, lows: list, lookback_days: int):
    sub_h = highs[-lookback_days:] if len(highs) >= lookback_days else highs
    sub_l = lows[-lookback_days:] if len(lows) >= lookback_days else lows
    hi = max(sub_h)
    lo = min(sub_l)
    pos_pct = round(((curr - lo) / (hi - lo)) * 100, 1) if hi > lo else 50.0
    return round(lo, 1), round(hi, 1), pos_pct


def analyze_us_box_strategy(stock_records: list, box_days: int):
    strict_list, other_candidates, price_rows = [], [], []

    for rec in stock_records:
        sym, name, curr, diff, pct = rec["symbol"], rec["name"], rec["curr"], rec["diff"], rec["pct"]
        closes, highs, lows, vols = rec["closes"], rec["highs"], rec["lows"], rec["vols"]

        d7, p7 = calc_period_change(curr, closes, 7)
        d30, p30 = calc_period_change(curr, closes, 30)
        d120, p120 = calc_period_change(curr, closes, 120)

        if len(closes) < max(130, box_days + 10):
            price_rows.append({
                "symbol": sym,
                "name": name,
                "price": curr,
                "diff": diff,
                "pct": pct,
                "diff_7d": d7,
                "pct_7d": p7,
                "diff_30d": d30,
                "pct_30d": p30,
                "diff_120d": d120,
                "pct_120d": p120,
                "status": "資料不足",
                "reject_reason": "歷史交易日不足 130 天，無法建立箱體模型"
            })
            continue

        avg_vol_shares = sum(vols[-20:]) / 20
        trend_len = 120 if box_days == 60 else min(len(closes), 200)
        ma_trend = sum(closes[-trend_len:]) / trend_len

        ma10 = sum(closes[-10:]) / 10
        ma20 = sum(closes[-20:]) / 20
        ma60 = sum(closes[-60:]) / 60
        ma_base = sum(closes[-box_days:]) / box_days
        ma_base_10d = sum(closes[-(box_days + 10):-10]) / box_days

        ma_spread = ((max(ma10, ma20, ma60) - min(ma10, ma20, ma60)) / min(ma10, ma20, ma60)) * 100
        ma_slope = (abs(ma_base - ma_base_10d) / ma_base_10d) * 100

        trim_idx = 2 if box_days == 60 else 3
        box_high = sorted(highs[-box_days:], reverse=True)[trim_idx]
        box_low = sorted(lows[-box_days:])[trim_idx]
        box_mid = (box_high + box_low) / 2
        amp_pct = ((box_high - box_low) / box_low) * 100

        buy_1 = round(box_low * 1.02, 2)
        buy_2 = round(box_low * 1.008, 2)
        sell_1 = round(box_mid, 2)
        sell_2 = round(box_high * 0.985, 2)
        stop_loss = round(box_low * 0.95, 2)

        if curr <= stop_loss:
            sig = "🚨 破底停損"
        elif curr <= buy_2:
            sig = "🟢🟢 第二批低吸區"
        elif curr <= buy_1:
            sig = "🟢 第一批低吸區"
        elif curr >= sell_2:
            sig = "🔴🔴 箱頂高拋區"
        elif curr >= sell_1:
            sig = "🟠 中軸高拋區"
        else:
            sig = "⏳ 箱體震盪中"

        if box_days == 60:
            amp_ok = (10.0 <= amp_pct <= 35.0)
            max_spread, max_slope = 7.5, 4.5
            amp_range_str = "10%~35%"
        else:
            amp_ok = (20.0 <= amp_pct <= 50.0)
            max_spread, max_slope = 10.0, 5.5
            amp_range_str = "20%~50%"

        strict_cond = (ma_spread <= max_spread and ma_slope <= max_slope and amp_ok)
        score_val = round(ma_spread + ma_slope * 1.5, 2)

        reasons = []
        if avg_vol_shares < 1_000_000:
            reasons.append("20日均量低於 100 萬股流動性門檻")
        if curr < ma_trend * 0.98:
            reasons.append(f"現價低於 {trend_len}日趨勢均線(${round(ma_trend, 1)})，屬於偏空弱勢格局")
        if not amp_ok:
            reasons.append(f"箱體振幅 {round(amp_pct, 1)}% 不在理想區間({amp_range_str})")
        if ma_spread > max_spread:
            reasons.append(f"短中期均線發散度 {round(ma_spread, 1)}% > {max_spread}%（處於單邊趨勢而非橫盤）")
        if ma_slope > max_slope:
            reasons.append(f"基準均線斜率 {round(ma_slope, 1)}% > {max_slope}%（趨勢傾斜過陡）")

        status_tag = "未入選"
        if avg_vol_shares >= 1_000_000 and curr >= ma_trend * 0.98:
            item = {
                "symbol": sym,
                "name": name,
                "price": curr,
                "box": f"{round(box_low, 1)} ~ {round(box_high, 1)}",
                "amp": round(amp_pct, 1),
                "buy_zone": f"{buy_2} ~ {buy_1}",
                "sell_zone": f"{sell_1} ~ {sell_2}",
                "stop_loss": stop_loss,
                "signal": sig,
                "score": score_val
            }
            if strict_cond:
                status_tag = "★ 高標準組"
                strict_list.append(item)
            else:
                other_candidates.append(item)

        price_rows.append({
            "symbol": sym,
            "name": name,
            "price": curr,
            "diff": diff,
            "pct": pct,
            "diff_7d": d7,
            "pct_7d": p7,
            "diff_30d": d30,
            "pct_30d": p30,
            "diff_120d": d120,
            "pct_120d": p120,
            "status": status_tag,
            "box": f"{round(box_low, 1)} ~ {round(box_high, 1)}",
            "amp": round(amp_pct, 1),
            "buy_zone": f"{buy_2} ~ {buy_1}",
            "sell_zone": f"{sell_1} ~ {sell_2}",
            "stop_loss": stop_loss,
            "signal": sig,
            "score": score_val,
            "reject_reason": "；".join(reasons) if reasons else "完全符合高標準橫盤箱體條件"
        })

    other_candidates.sort(key=lambda x: x["score"])
    relaxed_list = other_candidates[:5]
    relaxed_syms = {x["symbol"] for x in relaxed_list}
    for row in price_rows:
        if row["symbol"] in relaxed_syms:
            row["status"] = "☆ 放寬優選"
        elif row["status"] == "未入選" and row.get("reject_reason") == "完全符合高標準橫盤箱體條件":
            row["reject_reason"] = "基本條件合格，但綜合斜率乖離評分未擠進放寬優選前 5 名"

    return {"strict": strict_list, "relaxed": relaxed_list, "prices": price_rows}


def calc_us_etf_dip_targets(rec: dict, index_dd_pct: float, index_rsi: float, right_side_confirmed: bool):
    curr = rec["curr"]
    closes = rec["closes"]
    ma5 = round(sum(closes[-5:]) / 5, 2)
    recent_low = round(min(rec["lows"][-5:]), 2)

    left_low = round(min(curr * 0.99, recent_low), 2)
    left_high = round(curr, 2)
    left_zone = f"${left_low} ~ ${left_high}"

    right_low = ma5
    right_high = round(ma5 * 1.01, 2)
    right_zone = f"${right_low} ~ ${right_high}"

    left_active = (index_dd_pct <= -15.0 and index_rsi <= 25.0)
    if right_side_confirmed:
        action = f"🔥 80%主力買入：{right_zone}"
    elif left_active:
        action = f"🟢 20%試單買入：{left_zone}"
    else:
        action = f"⏳ 20%試單({left_zone}) / 80%站穩({right_zone})"

    return {
        "left_20_zone": left_zone,
        "right_80_zone": right_zone,
        "ma5": ma5,
        "dip_action": action
    }


def build_us_data():
    start_ts = time.time()
    tw_tz = timezone(timedelta(hours=8))
    now_tw = datetime.now(tw_tz)

    print("🚀 開始抓取美股 Yahoo Finance 報價...", flush=True)
    stock_records = []

    for sym in US_CANDIDATE_POOL:
        name = US_NAME_MAP.get(sym, sym)
        meta, timestamps, quote = fetch_yahoo_fast(sym, "2y")
        if not quote or not quote.get("close"):
            continue

        valid = [
            (ts, h, l, c, v)
            for ts, h, l, c, v in zip(timestamps, quote["high"], quote["low"], quote["close"], quote["volume"])
            if None not in (ts, h, l, c, v) and v > 0
        ]
        if not valid:
            continue

        valid_ts = [d[0] for d in valid]
        closes = [d[3] for d in valid]
        curr, diff, pct = get_accurate_daily_change(meta, valid_ts, closes, tz_offset_hours=-5)

        stock_records.append({
            "symbol": sym,
            "name": name,
            "curr": curr,
            "diff": diff,
            "pct": pct,
            "closes": closes,
            "highs": [d[1] for d in valid],
            "lows": [d[2] for d in valid],
            "vols": [d[4] for d in valid]
        })
        time.sleep(0.2)

    swing_60 = analyze_us_box_strategy(stock_records, 60)
    swing_120 = analyze_us_box_strategy(stock_records, 120)

    crash_prices = []
    index_info = {}
    market_level = {}

    for idx_sym in ["%5EGSPC", "%5ENDX"]:
        raw_sym = "^GSPC" if "GSPC" in idx_sym else "^NDX"
        name = US_NAME_MAP[raw_sym]
        meta, timestamps, quote = fetch_yahoo_fast(idx_sym, "2y")
        if quote and quote.get("close"):
            valid = [
                (ts, h, l, c)
                for ts, h, l, c in zip(timestamps, quote["high"], quote["low"], quote["close"])
                if None not in (ts, h, l, c)
            ]
            valid_ts = [d[0] for d in valid]
            closes = [d[3] for d in valid]
            highs = [d[1] for d in valid]
            lows = [d[2] for d in valid]

            curr_idx, diff_idx, pct_idx = get_accurate_daily_change(meta, valid_ts, closes, tz_offset_hours=-5)
            d7, p7 = calc_period_change(curr_idx, closes, 7)
            d30, p30 = calc_period_change(curr_idx, closes, 30)
            d120, p120 = calc_period_change(curr_idx, closes, 120)

            low_120, high_120, pos_120 = calc_level_position(curr_idx, highs, lows, 120)
            low_200, high_200, pos_200 = calc_level_position(curr_idx, highs, lows, 250)

            peak_120 = high_120
            dd_pct = round(((curr_idx - peak_120) / peak_120) * 100, 2)
            ma5 = round(sum(closes[-5:]) / 5, 2)
            ma5_prev = round(sum(closes[-6:-1]) / 5, 2)
            ma200 = round(sum(closes[-200:]) / min(len(closes), 200), 2)

            deltas = [closes[i] - closes[i - 1] for i in range(len(closes) - 14, len(closes))]
            gains = sum(d for d in deltas if d > 0) / 14
            losses = sum(-d for d in deltas if d < 0) / 14
            rsi = round(100 - (100 / (1 + (gains / losses))), 1) if losses > 0 else 100.0

            left_20_trigger = (dd_pct <= -15.0) and (rsi <= 25.0)
            two_days_above_ma5 = (closes[-2] > ma5_prev) and (curr_idx > ma5)
            ma5_turning_up = (ma5 >= ma5_prev)
            not_breaking_low = (lows[-1] >= min(lows[-3:]))
            right_80_confirmed = (dd_pct <= -15.0) and two_days_above_ma5 and ma5_turning_up and not_breaking_low

            idx_left_20_price = round(peak_120 * 0.85, 1)
            idx_right_80_zone = f"{ma5} ~ {round(ma5 * 1.008, 1)}"

            if raw_sym == "^GSPC":
                if pos_200 >= 80.0:
                    zone_label = "🔴 年度相對高檔區（水位 ≥ 80%）"
                    invest_advice = "美股核心50%採『25%定期定額＋25%等S&P500回檔8~10%再分批加碼』；波段30%嚴守箱頂高拋；預備金20%待命。"
                elif pos_200 >= 35.0:
                    zone_label = "🟡 年度中軸震盪區（水位 35% ~ 79%）"
                    invest_advice = "美股處於多空平衡區，按『50%核心分批建倉＋30%箱體波段＋20%預備金』標準紀律運作。"
                else:
                    zone_label = "🟢 年度低檔超跌區（水位 < 35%）"
                    invest_advice = "美股進入長線低估區！可加速投入 SPY/QQQ 核心加碼金，並依訊號啟動預備金（20%試單＋80%站穩主力單）。"

                market_level = {
                    "symbol": "^GSPC",
                    "name": "S&P 500 指數",
                    "curr": curr_idx,
                    "half_year": {"low": low_120, "high": high_120, "pos_pct": pos_120},
                    "one_year": {"low": low_200, "high": high_200, "pos_pct": pos_200},
                    "zone_label": zone_label,
                    "invest_advice": invest_advice
                }

                if dd_pct > -15.0:
                    verdict = f"🟢 正常位階（未達 -15% 門檻，保留 100% 預備金｜左側20%警戒線：{idx_left_20_price} 點）"
                elif right_80_confirmed:
                    verdict = f"🔥【80% 右側主力單確認！】連續 2 日站穩 5MA 且均線翻揚，買入區間：{idx_right_80_zone}"
                elif left_20_trigger and not two_days_above_ma5:
                    verdict = f"🟢【20% 左側極端超跌試單觸發！】回檔 {dd_pct}% 且 RSI={rsi}≤25，可先打 20% 試單；剩餘 80% 等站穩 {idx_right_80_zone}"
                elif not two_days_above_ma5:
                    verdict = f"⚠️ 下跌尋底中（未達 RSI≤25 且未連 2 日站穩 5MA），嚴防假反彈！80% 主力買點需站穩：{idx_right_80_zone}"
                else:
                    verdict = f"⏳ 已站上 5MA 但 5 日線仍在下彎，等待均線走平確認（80% 主力參考價：{idx_right_80_zone}）"

                etf_targets = []
                rec_map = {r["symbol"]: r for r in stock_records}
                for etf_sym in ("SPY", "QQQ", "SOXX"):
                    if etf_sym in rec_map:
                        r = rec_map[etf_sym]
                        t_info = calc_us_etf_dip_targets(r, dd_pct, rsi, right_80_confirmed)
                        etf_targets.append({
                            "symbol": etf_sym,
                            "name": r["name"],
                            "price": r["curr"],
                            "left_20_zone": t_info["left_20_zone"],
                            "right_80_zone": t_info["right_80_zone"],
                            "dip_action": t_info["dip_action"]
                        })

                index_info = {
                    "index_now": curr_idx,
                    "peak_120": round(peak_120, 1),
                    "dd_pct": dd_pct,
                    "ma5": ma5,
                    "ma200": ma200,
                    "rsi": rsi,
                    "left_20_price": idx_left_20_price,
                    "right_80_zone": idx_right_80_zone,
                    "left_20_active": left_20_trigger,
                    "right_80_active": right_80_confirmed,
                    "etf_targets": etf_targets,
                    "verdict": verdict
                }

            crash_prices.append({
                "symbol": raw_sym,
                "name": name,
                "price": curr_idx,
                "diff": diff_idx,
                "pct": pct_idx,
                "diff_7d": d7,
                "pct_7d": p7,
                "diff_30d": d30,
                "pct_30d": p30,
                "diff_120d": d120,
                "pct_120d": p120,
                "status": f"20%試單≤{idx_left_20_price} | 80%站穩{idx_right_80_zone}",
                "reject_reason": verdict if raw_sym == "^GSPC" else "Nasdaq 100 大盤參考指標"
            })
        time.sleep(0.2)

    for row in swing_60["prices"]:
        if row["symbol"] in ("SPY", "QQQ", "SOXX"):
            row_copy = dict(row)
            rec = next((r for r in stock_records if r["symbol"] == row["symbol"]), None)
            if rec and index_info:
                t_info = calc_us_etf_dip_targets(rec, index_info["dd_pct"], index_info["rsi"], index_info["right_80_active"])
                row_copy["status"] = t_info["dip_action"]
            crash_prices.append(row_copy)

    tw_time_str = now_tw.strftime("%Y-%m-%d %H:%M:%S")
    output = {
        "updated_at": tw_time_str,
        "market_level": market_level,
        "swing": swing_60,
        "swing_60": swing_60,
        "swing_120": swing_120,
        "crash": {"index_info": index_info, "prices": crash_prices}
    }

    with open("us_data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"✅ 美股 us_data.json 更新完成（共 {len(stock_records)} 檔，耗時 {round(time.time() - start_ts, 1)} 秒）", flush=True)


if __name__ == "__main__":
    build_us_data()
