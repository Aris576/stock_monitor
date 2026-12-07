import json
import time
import subprocess
from datetime import datetime, timedelta, timezone

CANDIDATE_POOL = [
    "2885.TW", "2883.TW", "2891.TW", "2886.TW", "2412.TW",
    "3037.TW", "6282.TW", "2382.TW", "3231.TW", "2301.TW",
    "2313.TW", "3044.TW", "2308.TW", "00919.TW", "00878.TW", "0056.TW", "0050.TW"
]

STOCK_NAME_MAP = {
    "^TWII": "台灣加權指數",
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
                return r.get("meta", {}), r["indicators"]["quote"][0]
    except Exception as e:
        print(f"⚠️ [{symbol}] 略過: {e}", flush=True)
    return {}, None


def calc_period_change(curr: float, closes: list, lookback_days: int):
    if len(closes) <= lookback_days:
        base = closes[0]
    else:
        base = closes[-(lookback_days + 1)]
    diff = round(curr - base, 2)
    pct = round((diff / base) * 100, 2) if base else 0.0
    return diff, pct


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
                "symbol": sym, "name": name, "price": curr,
                "box": f"{round(box_low, 1)} ~ {round(box_high, 1)}",
                "amp": round(amp_pct, 1),
                "buy_zone": f"{buy_2} ~ {buy_1}",
                "sell_zone": f"{sell_1} ~ {sell_2}",
                "stop_loss": stop_loss, "signal": sig,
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
            "diff_7d
