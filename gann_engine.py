#!/usr/bin/env python3
"""
Gann & Fibonacci Multi-Timeframe Engine (NSE F&O Elite 100 Stocks, 8 Sectors)
Features:
- Updated 100 F&O Elite Stocks & 8 Sectors (incl. ETERNAL, LTM, TMPV, 360ONE, ADANIPOWER)
- Multi-timeframe analysis: Daily, Weekly, Monthly
- Gann Square of 9 (both Swing Base & Current LTP reference)
- Gann Time Cycles (30, 45, 60, 90, 120, 144, 180, 270, 360 days)
- Dynamic Fibonacci Retracement levels (0.236, 0.382, 0.5, 0.618, 0.786)
- Auto-filter for Next 2-Day Cycle Alerts across Daily/Weekly/Monthly
- Lunar Phase (New/Full/Quarter Moon) & Solstice/Equinox flags
- Optional Telegram & Email alert dispatch via environment variables
"""

import json
import math
import os
import smtplib
from datetime import datetime, timedelta, timezone
from email.mime.text import MIMEText
from urllib import request, parse

try:
    import yfinance as yf
except ImportError:
    yf = None

# ==============================================================================
# 1. UPDATED 100 ELITE F&O STOCKS & 8 SECTORS
# ==============================================================================
STOCK_SECTORS = {
    # 1. Banking & Financials (21)
    "HDFCBANK": "Banking & Financials",
    "SBIN": "Banking & Financials",
    "ICICIBANK": "Banking & Financials",
    "AXISBANK": "Banking & Financials",
    "KOTAKBANK": "Banking & Financials",
    "INDUSINDBK": "Banking & Financials",
    "PNB": "Banking & Financials",
    "BANKBARODA": "Banking & Financials",
    "CANBK": "Banking & Financials",
    "IDFCFIRSTB": "Banking & Financials",
    "FEDERALBNK": "Banking & Financials",
    "AUBANK": "Banking & Financials",
    "BAJFINANCE": "Banking & Financials",
    "BAJAJFINSV": "Banking & Financials",
    "JIOFIN": "Banking & Financials",
    "SHRIRAMFIN": "Banking & Financials",
    "CHOLAFIN": "Banking & Financials",
    "MUTHOOTFIN": "Banking & Financials",
    "MANAPPURAM": "Banking & Financials",
    "ABCAPITAL": "Banking & Financials",
    "LTF": "Banking & Financials",

    # 2. Capital Markets & Broking (9)
    "BSE": "Capital Markets & Broking",
    "CDSL": "Capital Markets & Broking",
    "MCX": "Capital Markets & Broking",
    "ANGELONE": "Capital Markets & Broking",
    "360ONE": "Capital Markets & Broking",
    "MOTILALOFS": "Capital Markets & Broking",
    "HDFCAMC": "Capital Markets & Broking",
    "KFINTECH": "Capital Markets & Broking",
    "POLICYBZR": "Capital Markets & Broking",

    # 3. IT, Tech & Digital (15)
    "INFY": "IT, Tech & Digital",
    "TCS": "IT, Tech & Digital",
    "HCLTECH": "IT, Tech & Digital",
    "WIPRO": "IT, Tech & Digital",
    "TECHM": "IT, Tech & Digital",
    "LTM": "IT, Tech & Digital",
    "PERSISTENT": "IT, Tech & Digital",
    "COFORGE": "IT, Tech & Digital",
    "TATAELXSI": "IT, Tech & Digital",
    "KPITTECH": "IT, Tech & Digital",
    "ETERNAL": "IT, Tech & Digital",
    "SWIGGY": "IT, Tech & Digital",
    "NYKAA": "IT, Tech & Digital",
    "NAUKRI": "IT, Tech & Digital",
    "PAYTM": "IT, Tech & Digital",

    # 4. Auto & Ancillaries (8)
    "TMPV": "Auto & Ancillaries",
    "M&M": "Auto & Ancillaries",
    "MARUTI": "Auto & Ancillaries",
    "BAJAJ-AUTO": "Auto & Ancillaries",
    "HEROMOTOCO": "Auto & Ancillaries",
    "EICHERMOT": "Auto & Ancillaries",
    "TVSMOTOR": "Auto & Ancillaries",
    "MOTHERSON": "Auto & Ancillaries",

    # 5. Pharma & Healthcare (8)
    "SUNPHARMA": "Pharma & Healthcare",
    "CIPLA": "Pharma & Healthcare",
    "DRREDDY": "Pharma & Healthcare",
    "LUPIN": "Pharma & Healthcare",
    "LAURUSLABS": "Pharma & Healthcare",
    "GLENMARK": "Pharma & Healthcare",
    "AUROPHARMA": "Pharma & Healthcare",
    "DIVISLAB": "Pharma & Healthcare",

    # 6. Defence, Railways & Power (15)
    "HAL": "Defence, Railways & Power",
    "BEL": "Defence, Railways & Power",
    "BDL": "Defence, Railways & Power",
    "COCHINSHIP": "Defence, Railways & Power",
    "MAZDOCK": "Defence, Railways & Power",
    "RVNL": "Defence, Railways & Power",
    "BHEL": "Defence, Railways & Power",
    "PFC": "Defence, Railways & Power",
    "RECLTD": "Defence, Railways & Power",
    "TATAPOWER": "Defence, Railways & Power",
    "ADANIPOWER": "Defence, Railways & Power",
    "JSWENERGY": "Defence, Railways & Power",
    "SUZLON": "Defence, Railways & Power",
    "CGPOWER": "Defence, Railways & Power",
    "LT": "Defence, Railways & Power",

    # 7. Metals, Adani & Energy (7)
    "RELIANCE": "Metals, Adani & Energy",
    "ADANIENT": "Metals, Adani & Energy",
    "ADANIPORTS": "Metals, Adani & Energy",
    "VEDL": "Metals, Adani & Energy",
    "HINDALCO": "Metals, Adani & Energy",
    "JSWSTEEL": "Metals, Adani & Energy",
    "JINDALSTEL": "Metals, Adani & Energy",

    # 8. Consumer, Retail & Realty (17)
    "ASIANPAINT": "Consumer, Retail & Realty",
    "ULTRACEMCO": "Consumer, Retail & Realty",
    "TITAN": "Consumer, Retail & Realty",
    "KALYANKJIL": "Consumer, Retail & Realty",
    "TRENT": "Consumer, Retail & Realty",
    "DMART": "Consumer, Retail & Realty",
    "VBL": "Consumer, Retail & Realty",
    "VOLTAS": "Consumer, Retail & Realty",
    "DIXON": "Consumer, Retail & Realty",
    "POLYCAB": "Consumer, Retail & Realty",
    "DLF": "Consumer, Retail & Realty",
    "GODREJPROP": "Consumer, Retail & Realty",
    "OBEROIRLTY": "Consumer, Retail & Realty",
    "LODHA": "Consumer, Retail & Realty",
    "BHARTIARTL": "Consumer, Retail & Realty",
    "INDIGO": "Consumer, Retail & Realty",
    "INDHOTEL": "Consumer, Retail & Realty",
}

STOCKS = list(STOCK_SECTORS.keys())

TICKER_MAP = {
    "360ONE": "360ONE.NS",
    "LTM": "LTM.NS",          # Change to "LTIM.NS" if LTM.NS returns empty
    "TMPV": "TMPV.NS",        # Change to "TATAMOTORS.NS" if needed
    "ETERNAL": "ETERNAL.NS",  # Change to "ZOMATO.NS" if needed
}

CYCLE_DAYS = [30, 45, 60, 90, 120, 144, 180, 270, 360]
ANGLES = [45, 90, 135, 180, 225, 270, 315, 360]
FIB_RATIOS = (0.236, 0.382, 0.5, 0.618, 0.786)

# ==============================================================================
# 2. GANN, FIBONACCI & ASTRO HELPERS
# ==============================================================================
def calc_gann_sq9(base_price):
    if not base_price or base_price <= 0:
        return {}
    root = math.sqrt(base_price)
    levels = {}
    for deg in ANGLES:
        step = deg / 180.0
        levels[f"+{deg}"] = round((root + step) ** 2, 2)
        down = root - step
        levels[f"-{deg}"] = round((down ** 2), 2) if down > 0 else 0.0
    return levels


def calc_fib_levels(swing_low, swing_high, direction="up"):
    if swing_low is None or swing_high is None:
        return {}
    diff = swing_high - swing_low
    if diff <= 0:
        return {}
    if direction == "up":
        return {str(r): round(swing_high - diff * r, 2) for r in FIB_RATIOS}
    return {str(r): round(swing_low + diff * r, 2) for r in FIB_RATIOS}


def get_lunar_phase_tag(dt=None):
    if dt is None:
        dt = datetime.now(timezone.utc)
    ref = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
    synodic = 29.53058867
    days_since = (dt - ref).total_seconds() / 86400.0
    age = days_since % synodic
    if age < 1.8 or age > 27.7:
        return "New Moon"
    if 13.0 <= age <= 16.5:
        return "Full Moon"
    if 6.0 <= age <= 9.0:
        return "First Quarter"
    if 20.5 <= age <= 23.5:
        return "Third Quarter"
    return f"Day {int(round(age))}"


def get_seasonal_window_tag(dt=None):
    if dt is None:
        dt = datetime.now()
    m, d = dt.month, dt.day
    if m == 3 and 18 <= d <= 23:
        return "Spring Equinox"
    if m == 6 and 18 <= d <= 23:
        return "Summer Solstice"
    if m == 9 and 20 <= d <= 25:
        return "Autumn Equinox"
    if m == 12 and 19 <= d <= 24:
        return "Winter Solstice"
    return ""


def find_major_swings(df, lookback_bars=180, exclude_last=5):
    if df is None or df.empty:
        return None, None
    window = df.iloc[:-exclude_last] if len(df) > exclude_last + 10 else df
    window = window.tail(lookback_bars)
    if window.empty:
        return None, None

    low_idx = window["Low"].idxmin()
    high_idx = window["High"].idxmax()

    low_info = {
        "price": round(float(window.loc[low_idx, "Low"]), 2),
        "date": low_idx.strftime("%Y-%m-%d"),
    }
    high_info = {
        "price": round(float(window.loc[high_idx, "High"]), 2),
        "date": high_idx.strftime("%Y-%m-%d"),
    }
    return low_info, high_info


def build_cycles(base_date_str, today_date):
    base_dt = datetime.strptime(base_date_str, "%Y-%m-%d").date()
    cycles = []
    for c in CYCLE_DAYS:
        target_dt = base_dt + timedelta(days=c)
        dte = (target_dt - today_date).days
        cycles.append({
            "cycle": c,
            "next_date": target_dt.strftime("%Y-%m-%d"),
            "days_to_event": dte,
        })
    return cycles


def analyze_timeframe(df, today_date, lookback_bars=180):
    low_info, high_info = find_major_swings(df, lookback_bars=lookback_bars)
    if not low_info or not high_info:
        return {}

    low_block = {
        "base_price": low_info["price"],
        "base_date": low_info["date"],
        "sq9": calc_gann_sq9(low_info["price"]),
        "cycles": build_cycles(low_info["date"], today_date),
    }
    high_block = {
        "base_price": high_info["price"],
        "base_date": high_info["date"],
        "sq9": calc_gann_sq9(high_info["price"]),
        "cycles": build_cycles(high_info["date"], today_date),
    }

    direction = "up" if low_info["date"] < high_info["date"] else "down"
    fib_block = {
        "direction": direction,
        "swing_low": low_info["price"],
        "swing_high": high_info["price"],
        "levels": calc_fib_levels(low_info["price"], high_info["price"], direction=direction),
    }

    return {
        "low": low_block,
        "high": high_block,
        "fib": fib_block,
    }


# ==============================================================================
# 3. NEXT 2-DAY ALERT FILTER (DAILY / WEEKLY / MONTHLY)
# ==============================================================================
def collect_upcoming_2d_cycles(data, max_days=2):
    hits = []
    stocks = data.get("stocks", [])
    for item in stocks:
        symbol = item.get("symbol", "UNKNOWN")
        sector = item.get("sector", "")
        for tf in ("daily", "weekly", "monthly"):
            tf_block = item.get(tf) or {}
            for side in ("low", "high"):
                side_block = tf_block.get(side) or {}
                for c in side_block.get("cycles") or []:
                    dte = c.get("days_to_event")
                    if isinstance(dte, (int, float)) and 0 <= dte <= max_days:
                        hits.append({
                            "symbol": symbol,
                            "sector": sector,
                            "tf": tf.upper(),
                            "side": side.upper(),
                            "cycle": c.get("cycle", ""),
                            "days_to_event": int(dte),
                            "next_date": c.get("next_date", ""),
                        })
    hits.sort(key=lambda x: (x["days_to_event"], x["symbol"], x["tf"]))
    return hits


def format_2d_alert_message(hits, lunar_tag="", seasonal_tag=""):
    header_bits = [f"Gann Cycle Alert (Next 2 Days) — {len(hits)} hits"]
    if lunar_tag:
        header_bits.append(f"Lunar: {lunar_tag}")
    if seasonal_tag:
        header_bits.append(f"Window: {seasonal_tag}")

    if not hits:
        return " | ".join(header_bits) + "\nDaily/Weekly/Monthly mein agle 2 din mein koi cycle due nahi hai."

    lines = [" | ".join(header_bits)]
    for h in hits[:45]:
        lines.append(
            f"• {h['symbol']} ({h['sector']}) | {h['tf']} {h['side']} | {h['cycle']}d | in {h['days_to_event']}d ({h['next_date']})"
        )
    if len(hits) > 45:
        lines.append(f"...aur {len(hits) - 45} entries baaki hain.")
    return "\n".join(lines)


# ==============================================================================
# 4. NOTIFICATIONS (TELEGRAM & EMAIL)
# ==============================================================================
def send_telegram(message):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        return False
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = parse.urlencode({"chat_id": chat_id, "text": message}).encode("utf-8")
    req = request.Request(url, data=payload, method="POST")
    with request.urlopen(req, timeout=15) as resp:
        return resp.status == 200


def send_email(subject, body):
    host = os.getenv("SMTP_HOST")
    port = int(os.getenv("SMTP_PORT", "587"))
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASS")
    to_addr = os.getenv("ALERT_EMAIL_TO")
    if not (host and user and password and to_addr):
        return False
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = to_addr
    with smtplib.SMTP(host, port, timeout=15) as server:
        server.starttls()
        server.login(user, password)
        server.sendmail(user, [to_addr], msg.as_string())
    return True


# ==============================================================================
# 5. MAIN RUNNER
# ==============================================================================
def fetch_ticker_df(symbol, period, interval):
    yf_symbol = TICKER_MAP.get(symbol, f"{symbol}.NS")
    df = yf.download(yf_symbol, period=period, interval=interval, progress=False, auto_adjust=False)
    if df is None or df.empty:
        return None
    if hasattr(df.columns, "levels") and df.columns.nlevels > 1:
        df.columns = df.columns.get_level_values(0)
    return df


def main():
    if yf is None:
        raise RuntimeError("yfinance is not installed. Run: pip install yfinance")

    now = datetime.now()
    today_date = now.date()
    lunar_tag = get_lunar_phase_tag()
    seasonal_tag = get_seasonal_window_tag(now)

    results = []
    missing_symbols = []

    for sym in STOCKS:
        sector = STOCK_SECTORS[sym]
        df_d = fetch_ticker_df(sym, period="2y", interval="1d")
        if df_d is None or df_d.empty:
            missing_symbols.append(sym)
            continue

        ltp = round(float(df_d["Close"].iloc[-1]), 2)
        df_w = fetch_ticker_df(sym, period="5y", interval="1wk")
        df_m = fetch_ticker_df(sym, period="10y", interval="1mo")

        results.append({
            "symbol": sym,
            "sector": sector,
            "ltp": ltp,
            "ltp_sq9": calc_gann_sq9(ltp),
            "daily": analyze_timeframe(df_d, today_date, lookback_bars=180),
            "weekly": analyze_timeframe(df_w, today_date, lookback_bars=104),
            "monthly": analyze_timeframe(df_m, today_date, lookback_bars=60),
        })

    payload = {
        "updated_at": now.strftime("%Y-%m-%d %H:%M IST"),
        "total_stocks": len(results),
        "missing_symbols": missing_symbols,
        "lunar_phase": lunar_tag,
        "seasonal_window": seasonal_tag,
        "stocks": results,
    }

    upcoming_2d = collect_upcoming_2d_cycles(payload, max_days=2)
    payload["upcoming_2d"] = upcoming_2d

    with open("gann_data.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    alert_text = format_2d_alert_message(upcoming_2d, lunar_tag, seasonal_tag)
    print(alert_text)
    if missing_symbols:
        print(f"Missing symbols ({len(missing_symbols)}): {', '.join(missing_symbols)}")

    send_telegram(alert_text)
    send_email(f"Gann 2-Day Alert — {today_date}", alert_text)


if __name__ == "__main__":
    main()
