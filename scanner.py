# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import time
import logging
from datetime import datetime
import os
from dotenv import load_dotenv
import MetaTrader5 as mt5
import pandas as pd
import pandas_ta as ta
import requests

# Load environment variables from .env file
load_dotenv()

# -------------------------------------------------
#               CONFIGURATION
# -------------------------------------------------

CONFIG = {
    # --- MetaTrader 5 ---
    "MT5_LOGIN":    int(os.getenv("MT5_LOGIN", "262426817")),
    "MT5_PASSWORD": os.getenv("MT5_PASSWORD", "your_password_here"),
    "MT5_SERVER":   os.getenv("MT5_SERVER", "Exness-MT5Trial16"),

    # --- Telegram ---
    "TELEGRAM_TOKEN":   os.getenv("TELEGRAM_TOKEN", "your_telegram_bot_token_here"),
    "TELEGRAM_CHAT_ID": os.getenv("TELEGRAM_CHAT_ID", "your_telegram_chat_id_here"),

    # --- Scanner Settings ---
    "SYMBOL":        os.getenv("SYMBOL", "XAUUSDm"),
    "TIMEFRAME":     mt5.TIMEFRAME_M5,
    "SCAN_INTERVAL": int(os.getenv("SCAN_INTERVAL", "60")),
    "CANDLES":       int(os.getenv("CANDLES", "200")),

    # --- Risk Settings ---
    "LOT_SIZE":      float(os.getenv("LOT_SIZE", "0.01")),
    "LEVERAGE":      int(os.getenv("LEVERAGE", "500")),
    "ACCOUNT_CCY":   "USD",
    "MIN_CONFIDENCE": int(os.getenv("MIN_CONFIDENCE", "60")),

    # --- Signal Duration ---
    "DURATION_MIN":  float(os.getenv("DURATION_MIN", "2.0")),
    "DURATION_MAX":  float(os.getenv("DURATION_MAX", "6.0")),
}

# -------------------------------------------------
#                  LOGGING
# -------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("xauusd_scanner.log", encoding="utf-8"),
    ]
)
log = logging.getLogger(__name__)

# -------------------------------------------------
#              TELEGRAM SENDER
# -------------------------------------------------

def send_telegram(message: str) -> bool:
    url = f"https://api.telegram.org/bot{CONFIG['TELEGRAM_TOKEN']}/sendMessage"
    payload = {
        "chat_id": CONFIG["TELEGRAM_CHAT_ID"],
        "text": message,
        "parse_mode": "HTML",
    }
    try:
        r = requests.post(url, data=payload, timeout=10)
        if r.status_code == 200:
            log.info("Telegram message sent OK.")
            return True
        else:
            log.error(f"Telegram error {r.status_code}: {r.text}")
            return False
    except Exception as e:
        log.error(f"Telegram exception: {e}")
        return False

# -------------------------------------------------
#               MT5 CONNECTION
# -------------------------------------------------



# -------------------------------------------------
#              FETCH CANDLE DATA
# -------------------------------------------------

def connect_mt5() -> bool:
    """Initialize and log in to MetaTrader 5."""
    # Force shutdown any existing connection
    try:
        mt5.shutdown()
        log.info("🔄 Closed previous MT5 connection")
    except:
        pass
    
    time.sleep(3)  # Wait for clean shutdown
    
    # Attempt 1: Try without explicit path first (auto-detect)
    log.info("🔌 Attempting MT5 initialization (auto-detect)...")
    if not mt5.initialize():
        log.warning("Auto-detect failed, trying explicit path...")
        
        # Attempt 2: Try with explicit path
        if not mt5.initialize(
            path=r"C:\Program Files\MetaTrader 5\terminal64.exe",
            timeout=10000
        ):
            error = mt5.last_error()
            log.error(f"MT5 initialize() failed: {error}")
            log.error("\n⚠️  CRITICAL: Please do the following:")
            log.error("  1. Close MetaTrader 5 COMPLETELY (window + tray)")
            log.error("  2. Wait 10 seconds")
            log.error("  3. Run this script again")
            log.error("  DO NOT login to MT5 desktop before running this script")
            return False
    
    log.info("✅ MT5 initialized")
    
    # Logout first if already logged in
    try:
        current_info = mt5.account_info()
        if current_info is not None:
            log.info(f"ℹ️ Already logged in as account {current_info.login}, logging out...")
            mt5.logout()
            time.sleep(2)
    except:
        pass
    
    # Try to login
    log.info(f"🔐 Attempting login to {CONFIG['MT5_SERVER']}...")
    authorized = mt5.login(
        login=CONFIG["MT5_LOGIN"],
        password=CONFIG["MT5_PASSWORD"],
        server=CONFIG["MT5_SERVER"],
        timeout=10000
    )
    
    if not authorized:
        error = mt5.last_error()
        log.error(f"❌ MT5 login failed: {error}")
        log.error("\n⚠️  TROUBLESHOOTING CHECKLIST:")
        log.error("  ✓ Account number: " + str(CONFIG["MT5_LOGIN"]))
        log.error("  ✓ Server name: " + CONFIG["MT5_SERVER"])
        log.error("  → Double-check these match YOUR account exactly")
        log.error("  → Server names are CASE-SENSITIVE")
        log.error("  → Try logging in via MT5 desktop first to verify credentials")
        mt5.shutdown()
        return False

    info = mt5.account_info()
    if info is None:
        log.error(f"Cannot get account info: {mt5.last_error()}")
        mt5.shutdown()
        return False
        
    log.info(f"✅ MT5 connected | Account: {info.login} | Balance: ${info.balance:.2f}")
    return True

# -------------------------------------------------
#              FETCH CANDLE DATA
# -------------------------------------------------

def get_candles(symbol: str, timeframe: int, count: int) -> pd.DataFrame | None:
    """Fetch OHLCV candles from MT5."""
    rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, count)
    if rates is None or len(rates) == 0:
        log.error(f"Failed to get rates for {symbol}: {mt5.last_error()}")
        return None

    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s")
    df.set_index("time", inplace=True)
    df.rename(columns={
        "open": "open", "high": "high",
        "low": "low", "close": "close", "tick_volume": "volume"
    }, inplace=True)
    return df

# -------------------------------------------------
#            TECHNICAL INDICATORS
# -------------------------------------------------

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    df.ta.ema(length=20,  append=True)
    df.ta.ema(length=50,  append=True)
    df.ta.ema(length=200, append=True)
    df.ta.rsi(length=14,  append=True)
    df.ta.macd(fast=12, slow=26, signal=9, append=True)
    df.ta.atr(length=14,  append=True)
    df.ta.bbands(length=20, append=True)
    df.ta.obv(append=True)
    df.ta.stoch(k=14, d=3, append=True)
    return df

# -------------------------------------------------
#             SIGNAL ANALYSIS
# -------------------------------------------------

def analyze_signal(df: pd.DataFrame):
    last  = df.iloc[-1]
    prev  = df.iloc[-2]

    buy_score  = 0
    sell_score = 0
    max_score  = 8

    # 1. EMA Trend
    ema20  = last.get("EMA_20")
    ema50  = last.get("EMA_50")
    ema200 = last.get("EMA_200")
    price  = last["close"]

    if ema20 and ema50 and ema200:
        if price > ema20 > ema50 > ema200:
            buy_score  += 2
        elif price < ema20 < ema50 < ema200:
            sell_score += 2
        elif price > ema50:
            buy_score  += 1
        elif price < ema50:
            sell_score += 1

    # 2. RSI
    rsi = last.get("RSI_14")
    if rsi:
        if rsi < 35:
            buy_score  += 1
        elif rsi > 65:
            sell_score += 1

    # 3. MACD
    macd_val  = last.get("MACD_12_26_9")
    macd_sig  = last.get("MACDs_12_26_9")
    macd_hist = last.get("MACDh_12_26_9")
    prev_hist = prev.get("MACDh_12_26_9")

    if macd_val and macd_sig:
        if macd_val > macd_sig and macd_hist and prev_hist and macd_hist > prev_hist:
            buy_score  += 1
        elif macd_val < macd_sig and macd_hist and prev_hist and macd_hist < prev_hist:
            sell_score += 1

    # 4. Bollinger Bands
    bb_upper = last.get("BBU_20_2.0")
    bb_lower = last.get("BBL_20_2.0")

    if bb_upper and bb_lower:
        if price <= bb_lower:
            buy_score  += 1
        elif price >= bb_upper:
            sell_score += 1

    # 5. Stochastic
    stoch_k = last.get("STOCHk_14_3_3")
    stoch_d = last.get("STOCHd_14_3_3")
    prev_k  = prev.get("STOCHk_14_3_3")
    prev_d  = prev.get("STOCHd_14_3_3")

    if stoch_k and stoch_d and prev_k and prev_d:
        if stoch_k < 25 and stoch_k > stoch_d and prev_k <= prev_d:
            buy_score  += 1
        elif stoch_k > 75 and stoch_k < stoch_d and prev_k >= prev_d:
            sell_score += 1

    # 6. Engulfing candle
    o, c   = last["open"], last["close"]
    po, pc = prev["open"], prev["close"]

    if (c > o) and (pc < po) and (c > po) and (o < pc):
        buy_score  += 1
    elif (c < o) and (pc > po) and (c < po) and (o > pc):
        sell_score += 1

    # Determine signal
    if buy_score <= sell_score and sell_score < 3:
        return None
    if buy_score < 3 and sell_score < 3:
        return None

    direction  = "BUY" if buy_score > sell_score else "SELL"
    confidence = round(min(max(buy_score, sell_score) / max_score * 100, 95))

    if confidence < CONFIG["MIN_CONFIDENCE"]:
        return None

    # ATR levels
    atr = last.get("ATRr_14")
    if not atr or atr == 0:
        atr = abs(last["high"] - last["low"])

    entry = round(price, 2)

    if direction == "BUY":
        sl = round(entry - 1.5 * atr, 2)
        tp = round(entry + 2.0 * atr, 2)
    else:
        sl = round(entry + 1.5 * atr, 2)
        tp = round(entry - 2.0 * atr, 2)

    rr_ratio = round(abs(tp - entry) / abs(sl - entry), 2)

    lot      = CONFIG["LOT_SIZE"]
    contract = 100

    gross_profit = round(abs(tp - entry) * lot * contract, 2)
    gross_loss   = round(abs(sl - entry) * lot * contract, 2)
    margin       = round((entry * lot * contract) / CONFIG["LEVERAGE"], 2)

    if confidence >= 80:
        strength = "VERY STRONG"
    elif confidence >= 70:
        strength = "STRONG"
    else:
        strength = "MODERATE"

    return {
        "symbol":       CONFIG["SYMBOL"],
        "direction":    direction,
        "strength":     strength,
        "confidence":   confidence,
        "entry":        entry,
        "sl":           sl,
        "tp":           tp,
        "rr":           rr_ratio,
        "duration_min": CONFIG["DURATION_MIN"],
        "duration_max": CONFIG["DURATION_MAX"],
        "lot":          lot,
        "margin":       margin,
        "pl_profit":    gross_profit,
        "pl_loss":      gross_loss,
        "timestamp":    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

# -------------------------------------------------
#              FORMAT MESSAGE
# -------------------------------------------------

def format_signal_message(s: dict) -> str:
    """Format the signal dict into a Telegram-ready message."""
    arrow  = "📈" if s["direction"] == "BUY"  else "📉"
    color  = "🟢" if s["direction"] == "BUY"  else "🔴"
    pl_str = f"+${s['pl_profit']:.2f} | −${s['pl_loss']:.2f}"

    msg = (
        f"🥇 <b>XAUUSD (Gold)</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"{arrow} <b>Direction:</b> {color} {s['direction']} — {s['strength']}\n"
        f"🎯 <b>Confidence:</b> {s['confidence']}%\n"
        f"📊 <b>High RR:</b> {s['rr']}:1\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💵 <b>Entry:</b>       <code>{s['entry']}</code>\n"
        f"🛑 <b>Stop Loss:</b>   <code>{s['sl']}</code>\n"
        f"🎯 <b>Take Profit:</b> <code>{s['tp']}</code>\n"
        f"📊 <b>Risk-Reward:</b> {s['rr']}:1\n"
        f"⏱️ <b>Duration:</b>    {s['duration_min']} – {s['duration_max']} hours\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📦 <b>Lot Size:</b>    {s['lot']:.3f}\n"
        f"🔒 <b>Margin:</b>      ${s['margin']:.2f} (1:{CONFIG['LEVERAGE']})\n"
        f"📉 <b>P/L:</b>         {pl_str}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🕐 <i>{s['timestamp']}</i>"
    )
    return msg

# -------------------------------------------------
#                MAIN LOOP
# -------------------------------------------------

def main():
    log.info("=" * 55)
    log.info("     XAUUSD GOLD SCANNER STARTING")
    log.info("=" * 55)

    if not connect_mt5():
        log.critical("Cannot connect to MT5. Exiting.")
        return

    send_telegram(
        "<b>XAUUSD Scanner STARTED</b>\n"
        f"Connected to MT5\n"
        f"Scanning every {CONFIG['SCAN_INTERVAL']}s\n"
        f"Min confidence: {CONFIG['MIN_CONFIDENCE']}%"
    )

    last_signal_direction = None
    last_signal_time      = None

    log.info(f"Scanning {CONFIG['SYMBOL']} every {CONFIG['SCAN_INTERVAL']} seconds...")

    while True:
        try:
            df = get_candles(CONFIG["SYMBOL"], CONFIG["TIMEFRAME"], CONFIG["CANDLES"])
            if df is None:
                log.warning("No candle data, retrying...")
                time.sleep(CONFIG["SCAN_INTERVAL"])
                continue

            df     = add_indicators(df)
            signal = analyze_signal(df)
            now    = datetime.now()

            if signal:
                is_duplicate = (
                    signal["direction"] == last_signal_direction and
                    last_signal_time is not None and
                    (now - last_signal_time).seconds < 300
                )

                if not is_duplicate:
                    msg = format_signal_message(signal)
                    log.info(f"SIGNAL: {signal['direction']} | Confidence: {signal['confidence']}% | Entry: {signal['entry']}")
                    send_telegram(msg)
                    last_signal_direction = signal["direction"]
                    last_signal_time      = now
                else:
                    log.info(f"Duplicate signal suppressed ({signal['direction']})")
            else:
                current_price = df.iloc[-1]["close"]
                log.info(f"No signal | Price: {current_price:.2f} | {now.strftime('%H:%M:%S')}")

        except KeyboardInterrupt:
            log.info("Scanner stopped by user.")
            send_telegram("<b>XAUUSD Scanner STOPPED</b>")
            mt5.shutdown()
            break

        except Exception as e:
            log.error(f"Unexpected error: {e}", exc_info=True)

        time.sleep(CONFIG["SCAN_INTERVAL"])


if __name__ == "__main__":
    main()