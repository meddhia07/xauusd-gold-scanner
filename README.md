# XAUUSD Gold Scanner

*Professional MetaTrader 5 + Telegram Trading Signal Scanner for XAUUSD (Gold)*

---

## 📋 Overview

XAUUSD Gold Scanner is a fully automated, real-time trading signal detection system for gold (XAUUSD) that integrates with **MetaTrader 5** and **Telegram**. The scanner uses advanced technical analysis with multiple indicators to generate high-confidence buy/sell signals with precise entry points, stop-loss levels, and take-profit targets.

**Key Features:**
- ✅ Real-time market scanning on 5-minute timeframes
- ✅ Multi-indicator technical analysis (EMA, RSI, MACD, Bollinger Bands, Stochastic)
- ✅ Confidence-based signal filtering (60%+ default threshold)
- ✅ Automated Telegram notifications with rich signal details
- ✅ Risk-Reward ratio calculation for each trade
- ✅ Duplicate signal suppression (300-second window)
- ✅ Secure credential management with `.env` file
- ✅ Professional logging to file and console

---

## 🚀 Features

### Technical Indicators
- **EMA** (20, 50, 200) - Trend identification
- **RSI (14)** - Overbought/oversold detection
- **MACD** - Momentum and trend confirmation
- **Bollinger Bands** - Volatility and price extremes
- **Stochastic** - Momentum oscillator
- **ATR (14)** - Volatility-based distance calculations
- **OBV** - Volume analysis
- **Engulfing Patterns** - Candlestick reversal signals

### Signal Generation
- Entry price with precision targeting
- Dynamic stop-loss calculation based on ATR
- Take-profit targets with 2:1+ risk-reward ratios
- Confidence scoring system (0-100%)
- Trade duration estimates
- P/L calculations per trade

### Notifications
- Telegram alerts with formatted message
- Signal strength classification (MODERATE, STRONG, VERY STRONG)
- Comprehensive trade details in each message
- Connection status updates

---

## 📦 Requirements

- **Python 3.8+**
- **MetaTrader 5** (installed and accessible)
- **Telegram Bot** (API token required)
- Dependencies listed in `requirements.txt`

---

## 💾 Installation

### Step 1: Clone the Repository
```bash
git clone https://github.com/dhia5555/xauusd-gold-scanner.git
cd xauusd-gold-scanner
```

### Step 2: Create Virtual Environment
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

---

## ⚙️ Configuration

### Step 1: Create `.env` File
Copy the template and add your credentials:
```bash
cp .env.example .env
```

### Step 2: Edit `.env` with Your Credentials
```env
# MetaTrader 5 Credentials
MT5_LOGIN=262426817
MT5_PASSWORD=your_actual_password
MT5_SERVER=Exness-MT5Trial16

# Telegram Bot Credentials
TELEGRAM_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id

# Scanner Settings (Optional - defaults provided)
SYMBOL=XAUUSDm
SCAN_INTERVAL=60
CANDLES=200
LOT_SIZE=0.01
LEVERAGE=500
MIN_CONFIDENCE=60
```

### Step 3: Get Telegram Bot Token
1. Open Telegram and search for `@BotFather`
2. Send `/newbot` and follow the instructions
3. Copy your token and paste in `.env`
4. Forward the chat ID by sending `/start` to your bot

### Step 4: Verify MetaTrader 5
- Ensure MetaTrader 5 is installed
- Note exact account login and server name
- Update `.env` with these values

---

## 🎯 Running the Scanner

### Basic Usage
```bash
# Ensure .venv is activated
python scanner.py
```

### Expected Output
```
2025-04-01 10:15:32 [INFO] =====================================================
2025-04-01 10:15:32 [INFO]      XAUUSD GOLD SCANNER STARTING
2025-04-01 10:15:32 [INFO] =====================================================
2025-04-01 10:15:35 [INFO] ✅ MT5 connected | Account: 262426817 | Balance: $5000.00
2025-04-01 10:15:35 [INFO] Scanning XAUUSDm every 60 seconds...
2025-04-01 10:15:36 [INFO] No signal | Price: 2345.67 | 10:15:36
2025-04-01 10:16:36 [INFO] SIGNAL: BUY | Confidence: 78% | Entry: 2345.50
```

### Stopping the Scanner
Press `Ctrl+C` in the terminal to gracefully shut down the scanner.

---

## 📊 Signal Message Example

When a signal is generated, you'll receive a Telegram message like:

```
🥇 XAUUSD (Gold)
━━━━━━━━━━━━━━━━━━━━━
📈 Direction: 🟢 BUY — STRONG
🎯 Confidence: 78%
📊 High RR: 2.5:1
━━━━━━━━━━━━━━━━━━━━━
💵 Entry:       2345.50
🛑 Stop Loss:   2335.20
🎯 Take Profit: 2360.38
📊 Risk-Reward: 2.5:1
⏱️ Duration:    2 – 6 hours
━━━━━━━━━━━━━━━━━━━━━
📦 Lot Size:    0.010
🔒 Margin:      $46.91 (1:500)
📉 P/L:         +$15.38 | −$6.15
━━━━━━━━━━━━━━━━━━━━━
🕐 2025-04-01 10:15:32
```

---

## 🔐 Security Best Practices

⚠️ **Important:** Never commit `.env` file to Git
- `.env` is in `.gitignore` by default
- Keep your credentials private
- Rotate Telegram tokens periodically
- Use strong passwords for MT5

---

## 📁 Project Structure

```
xauusd-gold-scanner/
├── scanner.py           # Main application
├── requirements.txt     # Python dependencies
├── .gitignore          # Git ignore rules
├── .env.example        # Environment template (commit this)
├── .env                # Actual credentials (DO NOT commit)
├── README.md           # This file
└── xauusd_scanner.log  # Application logs
```

---

## 🛠️ Troubleshooting

### MetaTrader 5 Connection Issues
```
Error: MT5 initialize() failed
```
**Solution:**
1. Close MetaTrader 5 completely (window + tray)
2. Wait 10 seconds
3. Run the scanner again
4. Do NOT login to MT5 desktop before running the script

### Telegram Messages Not Received
```
Error: Telegram error 401
```
**Solution:**
- Verify token is correct in `.env`
- Ensure chat ID is correct
- Test token: `https://api.telegram.org/bot{TOKEN}/getMe`

### Account Login Failed
```
Error: MT5 login failed
```
**Solution:**
- Double-check account number matches exactly
- Verify server name (case-sensitive)
- Try logging in via MT5 desktop first
- Check for IP restrictions on your account

### Symbol Not Found
```
Error: Failed to get rates for XAUUSDm
```
**Solution:**
- Verify symbol exists on your broker
- Try alternative symbols (XAUUSD, GOLD, etc.)
- Check EUUSD m suffix requirements

---

## 📈 Advanced Configuration

### Custom Timeframes
Edit `TIMEFRAME` in `.env` (values are MT5 constants):
- `1` = M1 (1-minute)
- `5` = M5 (5-minute)
- `15` = M15 (15-minute)
- `60` = H1 (1-hour)

### Risk Management
Adjust risk parameters in `.env`:
```env
LOT_SIZE=0.05          # Increase for more aggressive trading
LEVERAGE=100           # Decrease for lower margin requirement
MIN_CONFIDENCE=75      # Higher threshold = fewer signals
DURATION_MIN=1.0       # Expected minimum hold time
DURATION_MAX=4.0       # Expected maximum hold time
```

---

## 📝 Logging

Logs are saved to `xauusd_scanner.log` with timestamps and levels:
- **INFO** - Normal operation messages
- **WARNING** - Potential issues (no data, connection unstable)
- **ERROR** - Failures (MT5 error, Telegram error)
- **CRITICAL** - Fatal errors (cannot connect)

View logs:
```bash
tail -f xauusd_scanner.log
```

---

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## ⚠️ Disclaimer

**Trading Risk Warning:** This scanner is provided for educational and informational purposes only. Trading and investing carry substantial risk of loss. Past performance does not guarantee future results. 

- Never risk more than you can afford to lose
- Always use proper risk management
- Test strategies in a demo account first
- Verify all signals before trading real money
- Consult a financial advisor if uncertain

The authors are not responsible for trading losses resulting from the use of this software.

---

## 📄 License

This project is licensed under the MIT License - see below:

```
MIT License

Copyright (c) 2025 Dhia

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

## 📞 Support & Contact

For issues, questions, or suggestions:
- **GitHub Issues:** [Create an Issue](https://github.com/dhia5555/xauusd-gold-scanner/issues)
- **Telegram:** Send a message to [@dhia5555](https://t.me/dhia5555)

---

## 🎉 Acknowledgments

Built with:
- [MetaTrader5-Python](https://github.com/khramkov/MetaTrader5)
- [pandas](https://pandas.pydata.org/) - Data analysis
- [pandas-ta](https://github.com/twopirllc/pandas-ta) - Technical analysis
- [python-dotenv](https://github.com/theskumar/python-dotenv) - Environment variables
- [requests](https://requests.readthedocs.io/) - HTTP library

---

**Last Updated:** April 1, 2025  
**Version:** 1.0.0  
**Status:** Production Ready ✅
