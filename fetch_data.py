import json
import time
import subprocess
from datetime import datetime, timedelta, timezone

CANDIDATE_POOL = [
    "2330.TW",
    "2885.TW", "2883.TW", "2891.TW", "2886.TW", "2412.TW",
    "3037.TW", "6282.TW", "2382.TW", "3231.TW", "2301.TW",
    "2313.TW", "3044.TW", "2308.TW", "00919.TW", "00878.TW", "0056.TW", "0050.TW"
]

STOCK_NAME_MAP = {
    "^TWII": "台灣加權指數",
    "2330.TW": "台積電",
    "2885.TW": "元大金", "2883.TW": "凱基金", "2891.TW": "中信金", "2886.TW": "兆豐金",
    "2412.TW": "中華電", "3037.TW": "欣興",   "6282.TW": "康舒",   "2382.TW": "廣達",
    "3231.TW": "緯創",   "2301.TW": "光寶科", "2313.TW": "華通",   "3044.TW": "健鼎",
    "2308.TW": "台達電", "00919.TW": "群益台灣精選高息", "00878.TW": "國泰永續高股息",
    "0056.TW": "元大高股息", "0050.TW": "元大台灣50"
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


def get_accurate_daily_change(meta: dict, timestamps: list, closes: list, tz_offset_hours: int = 8):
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

    if tz_offset_hours == 8 and abs(pct) > 10.5 and len(closes) >= 2:
        alt_prev = round(float(closes[-2]), 2)
        alt_diff = round(curr - alt_prev, 2)
        alt_pct = round((alt_diff / alt_prev) * 100, 2) if alt_prev else 0.0
        if abs(alt_pct) <= 10.5:
            diff, pct = alt_diff, alt_pct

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


def analyze_box_strategy(stock_records: list, box_days: int):
    strict_list, other_candidates, price_rows = [], [], []

    for rec in stock_records:
        sym, name, curr, diff, pct = rec["symbol"], rec["name"], rec["curr"], rec["diff"], rec["pct"]
        closes, highs, lows, vols = rec["closes"], rec["highs"], rec["lows"], rec["vols"]

        d7, p7 = calc_period_change(curr, closes, 7)
        d30, p30 = calc_period_change(curr, closes, 30)
        d120, p120 = calc_period_change(curr, closes, 120)

        if len(closes) < max(130, box_days + 10):
            price_rows.append({
                "symbol": sym, "name": name, "price": curr,
                "diff": diff, "pct": pct,
                "diff_7d": d7, "pct_7d": p7,
                "diff_30d": d30, "pct_30d": p30,
                "diff_120d": d120, "pct_120d": p120,
                "status": "資料不足"
            })
            continue

        avg_vol = (sum(vols[-20:]) / 20) / 1000
        trend_len = 120 if box_days == 60 else min(len(closes), 240)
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
            amp_ok = (10.0 <= amp_pct <= 30.0)
            strict_cond = (ma_spread <= 6.5 and ma_slope <= 4.0 and amp_ok)
        else:
            amp_ok = (18.0 <= amp_pct <= 45.0)
            strict_cond = (ma_spread <= 9.0 and ma_slope <= 5.0 and amp_ok)

        status_tag = "未入選"
        if avg_vol >= 3000 and curr >= ma_trend * 0.98:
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
                "score": ma_spread + ma_slope * 1.5
            }
            if strict_cond:
                status_tag = "★ 高標準組"
                strict_list.append(item)
            else:
                other_candidates.append(item)

        price_rows.append({
            "symbol": sym, "name": name, "price": curr,
            "diff": diff, "pct": pct,
            "diff_7d": d7, "pct_7d": p7,
            "diff_30d": d30, "pct_30d": p30,
            "diff_120d": d120, "pct_120d": p120,
            "status": status_tag
        })

    other_candidates.sort(key=lambda x: x["score"])
    relaxed_list = other_candidates[:5]
    relaxed_syms = {x["symbol"] for x in relaxed_list}
    for row in price_rows:
        if row["symbol"] in relaxed_syms:
            row["status"] = "☆ 放寬優選"

    return {"strict": strict_list, "relaxed": relaxed_list, "prices": price_rows}


def calc_etf_dip_targets(rec: dict, index_dd_pct: float, index_rsi: float, right_side_confirmed: bool):
    curr = rec["curr"]
    closes = rec["closes"]
    ma5 = round(sum(closes[-5:]) / 5, 2)
    recent_low = round(min(rec["lows"][-5:]), 2)

    left_low = round(min(curr * 0.99, recent_low), 2)
    left_high = round(curr, 2)
    left_zone = f"{left_low} ~ {left_high}"

    right_low = ma5
    right_high = round(ma5 * 1.01, 2)
    right_zone = f"{right_low} ~ {right_high}"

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


def build_all_data():
    start_ts = time.time()
    tw_tz = timezone(timedelta(hours=8))
    now_tw = datetime.now(tw_tz)

    print("🚀 開始抓取台股 Yahoo Finance 報價...", flush=True)
    stock_records = []

    for sym in CANDIDATE_POOL:
        name = STOCK_NAME_MAP.get(sym, sym)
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
        curr, diff, pct = get_accurate_daily_change(meta, valid_ts, closes, tz_offset_hours=8)

        stock_records.append({
            "symbol": sym, "name": name, "curr": curr, "diff": diff, "pct": pct,
            "closes": closes, "highs": [d[1] for d in valid],
            "lows": [d[2] for d in valid], "vols": [d[4] for d in valid]
        })
        time.sleep(0.2)

    swing_60 = analyze_box_strategy(stock_records, 60)
    swing_120 = analyze_box_strategy(stock_records, 120)

    crash_prices = []
    index_info = {}
    market_level = {}
    meta, timestamps, quote = fetch_yahoo_fast("%5ETWII", "2y")
    if quote and quote.get("close"):
        valid = [
