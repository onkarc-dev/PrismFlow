# PRISMFlow – Personal Quant Operating System

PRISMFlow is a research-oriented quantitative trading platform designed for strategy development, backtesting, and live paper trading on Binance USDT markets. It enables traders to build, evaluate, and monitor systematic trading strategies in a safe, simulated environment without exposing real capital.

---

## Overview

PRISMFlow combines a modern web application with a high-performance C++ trading engine to provide an end-to-end workflow for quantitative strategy research and execution simulation.

Video Presentation and Demo Link :- https://screenrec.com/share/2sVkGIbjJf

The platform is intended exclusively for:

* Quantitative strategy research
* Paper trading and execution simulation
* Performance analysis and trade journaling
* Trading discipline and process improvement

---

## Key Features

### Web Platform

* Next.js frontend with a responsive user interface
* FastAPI backend with REST APIs
* Authentication and user management
* Strategy Builder for configurable trading logic

### Quantitative Engine

* C++17 low-latency trading engine
* Real Binance WebSocket market data ingestion
* Multi-symbol live paper trading
* Historical backtesting using cached Binance market data

### Trading & Analytics

* Trade Journal with detailed execution records
* Backtest reporting and performance summaries
* R-multiple analytics and equity tracking
* Quant Coach rule-based evaluation reports
* Session statistics and trade outcome analysis

---

## Safety Scope

PRISMFlow is strictly a research and simulation platform.

### The platform DOES NOT support:

* Real-money trading
* Live broker integrations
* Exchange order execution
* Exchange API key usage
* Automatic order placement

All trading activity within PRISMFlow is simulated.

---

## Supported Paper Trading Markets

PRISMFlow currently supports the following Binance USDT trading pairs:

* BTCUSDT
* ETHUSDT
* BNBUSDT
* SOLUSDT
* XRPUSDT
* ADAUSDT
* DOGEUSDT
* AVAXUSDT
* LINKUSDT
* TRXUSDT

---

# Local Setup (Windows)

## Prerequisites

* Python 3.12.x
* Node.js and npm
* Visual Studio Build Tools (C++)
* CMake
* Git (optional)

> **Note:** Python 3.12 is required. Python 3.13 is not officially supported.

---

## 1. Start the Backend

Open Command Prompt:

```bat
cd C:\Users\Admin\PRISMFlow_phase3_clean_final\apps\api

py -3.12 -m venv venv
venv\Scripts\activate

python --version
pip install -r requirements.txt

uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Expected output:

```text
Python 3.12.x
```

Backend URL:

```text
http://127.0.0.1:8000
```

---

## 2. Start the Frontend

Open a second Command Prompt:

```bat
cd C:\Users\Admin\PRISMFlow_phase3_clean_final\apps\web

npm install
npm run dev
```

Frontend URL:

```text
http://localhost:3000
```

---

## 3. Build the C++ Trading Engine

Open **Developer Command Prompt for Visual Studio**:

```bat
cd C:\Users\Admin\PRISMFlow_phase3_clean_final

cmake -S . -B build
cmake --build build --config Release
```

Verify the executable:

```bat
dir build\Release\prism_live_paper_trading.exe
```

Engine executable:

```text
build\Release\prism_live_paper_trading.exe
```

---

# Typical Workflow

1. Start the backend service.
2. Launch the frontend application.
3. Build the C++ engine.
4. Register or log in.
5. Open the Strategy Builder.
6. Configure trading parameters and symbols.
7. Save the strategy.
8. Run a backtest or start live paper trading.
9. Review results using:

   * Trade Journal
   * Analytics
   * Quant Coach

---

## Strategy Enhancements

### Higher-Timeframe EMA Trend Filter

PRISMFlow includes an optional trend confirmation layer.

Default configuration:

```text
5-Minute EMA20 > EMA50
```

Behavior:

* Long breakout-retest entries on the 15-second timeframe are allowed only when:

  ```text
  EMA20 > EMA50
  ```

* Otherwise, setups are rejected with:

```text
HTF_EMA_TREND_NOT_BULLISH
```

Backtest reports include:

* Whether the filter was enabled
* Number of setups rejected by the filter

---

## Notes

* Live paper trading consumes real Binance WebSocket market data.
* Historical backtesting uses Binance candle data and caches downloads locally.
* Initial historical downloads may take additional time.
* Closed-trade metrics use atomic snapshots to maintain dashboard consistency.
* Prices and unrealized profit/loss update continuously during paper sessions.

---

## Intended Audience

PRISMFlow is suitable for:

* Students exploring quantitative trading
* Retail traders transitioning to systematic approaches
* Researchers validating trading ideas
* Developers interested in trading infrastructure
* Educational demonstrations of trading system architecture

---

## Disclaimer

PRISMFlow is an educational and research platform.

It is **not financial advice**, is **not intended for live execution**, and should not be used to place real trades or manage real capital.

Users are solely responsible for validating strategies and understanding the risks associated with financial markets.

---

## Author

**Onkar Chougule**

PRISMFlow – Personal Quant Operating System

Designed for quantitative research, disciplined experimentation, and paper-trading simulation.
