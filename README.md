# NSE–BSE Arbitrage Paper Trading System

A modular trading simulator that identifies arbitrage opportunities between dual-listed stocks on Indian stock exchanges (NSE and BSE).

---

## Overview

This project simulates a **cross-market arbitrage strategy** where the same stock is traded on two exchanges. It detects price differences (spreads), evaluates profitability after transaction costs, and executes simulated trades.

The system is designed with a **clean, modular architecture**, making it scalable and easy to extend.

---

## Features

* Real-time arbitrage detection using basis point (bps) spreads
* Strategy engine with configurable transaction costs
* Trade execution simulator with realistic P&L calculation
* SQLite-based persistent storage using SQLAlchemy
* Interactive dashboard built with Streamlit
* Backtesting module (extensible)
* Modular architecture (core, services, data, UI layers)

---

## How It Works

1. Fetches live stock prices from Yahoo Finance
2. Calculates spread between NSE and BSE prices
3. Converts spread into **basis points (bps)**
4. Adjusts for transaction costs
5. Executes a trade if net spread exceeds threshold

---

## Strategy Logic

```
Spread (bps) = (BSE Price - NSE Price) / Mid Price × 10,000

Net Spread   = |Spread| - (2 × Transaction Cost)

Trade Signal = Net Spread > Threshold
```

---

## Tech Stack

* **Python**
* **Streamlit**
* **Pandas**
* **Plotly**
* **SQLAlchemy**
* **SQLite**
* **yfinance**

---

## Project Structure

```
arb-trader/
│
├── core/        # Strategy + execution logic
├── data/        # Market data fetching
├── services/    # Scanner & backtest logic
├── storage/     # Database models & repository
├── ui/          # Streamlit UI components
├── utils/       # Constants & helpers
│
├── main.py       # Main entry point
├── .env         # Config (not committed)
├── requirements.txt
```

---

## Setup & Run

### 1. Clone the repo

```bash
git clone https://github.com/your-username/cross-market-arbitrage.git
cd cross-market-arbitrage
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create `.env` file

```
DB_URL=sqlite:///arb.db
```

### 4. Run the app

```bash
streamlit run main.py
```

---

## Example Output

* Identifies profitable arbitrage opportunities
* Simulates trades with cost-adjusted P&L
* Displays trade history and cumulative performance

---

## Future Improvements

* Live WebSocket market data (low latency)
* FastAPI backend for scalability
* Advanced analytics (Sharpe ratio, drawdown)
* Cloud deployment
* Multi-user support

---

## Disclaimer

This project is for **educational purposes only**.
No real trades are executed. Market data may be delayed.

---
