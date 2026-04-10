# 🌾 Glean Harvester: AI-Assisted Mean Reversion Bot

**A fully automated quantitative trading bot designed for fee-free Canadian ETF mean reversion, featuring a deep-dive scalability and P&L case study.**

![Backtest Chart](link-to-your-chart-screenshot.png) *(Insert your Backtrader chart screenshot here)*

## 📖 Overview
Glean Harvester is a statistical mean-reversion engine built to hunt market panic in broad Canadian ETFs (specifically XIC.TO). It mathematically identifies extreme sell-offs, buys deeply oversold dips, and automatically exits when the asset snaps back to its historical average. 

While the core mathematical edge was highly profitable in backtesting, this repository also serves as a **case study in the unit economics of algorithmic trading**, proving why a profitable bot can still lose money on a small account due to infrastructure friction.

## 🛠️ The Stack
* **Python** 🐍
* **Backtrader** (Strategy Execution & Simulation Engine)
* **yfinance / pandas** (Data Pipeline)
* **Gemini 3.1 Pro** (Architecture & AI Orchestration)

## 🧠 The V3 Logic Flow
The bot utilizes a dual-confirmation entry system and a hard-capped risk management exit system.

1. **Fetch Historical Data:** (4-Year Period: Jan 2022 - Jan 2026)
2. **Calculate Indicators:** 20-day SMA, 2 Standard Deviation Bollinger Bands, and a 14-day RSI.
3. **Entry Condition (The Panic Trigger):** * Is Price < Lower Bollinger Band **AND** RSI < 40?
   * *Yes* ➔ Execute BUY order.
4. **Exit Condition (The Snap-Back or Time Stop):** * Has Price reverted to the SMA **OR** has the trade been open for 15 days?
   * *Yes* ➔ Execute SELL order to free capital.

## ⚖️ Friction Modeling (The "Lie Detector")
In algorithmic finance, most retail backtests look like money printers because they ignore the friction of the real world. To ensure this wasn't just curve-fitted fantasy, I explicitly hardcoded realistic friction into the engine:
* **ECN Fees:** Modeled a strict $0.0035 per-share fee on every single order.
* **Slippage:** Modeled a 0.05% execution penalty to account for bad fills at the bid/ask spread during market panic.

## 📊 V3 Backtest Results (Gross Edge)
* **Asset Tested:** iShares Core S&P/TSX Capped Composite Index ETF (XIC.TO)
* **Starting Capital:** $5,000.00
* **Gross Net Profit:** ~34.2% *(After ECN fees & slippage!)*
* **Win Rate:** 83.3% (15 Wins / 3 Losses)
* **Avg Hold Time (Winners):** 8.2 days
* **Avg Hold Time (Losers):** 14.3 days *(Cut ruthlessly by the 15-day Time Stop)*

---

## 📉 Case Study: The Fixed Cost Trap & P&L Scalability
*(See `scalability_chart.png` in repo for visual data)*

While the strategy yields a 34% gross cumulative return over 4 years, running a fully automated algorithmic bot requires continuous infrastructure. I ran a realistic P&L model factoring in a cloud VPS, live TSX data API (~$19/month or $912 over 4 years), and standard IBKR automated broker commissions ($0.01/share).

**The Reality Check:**
* **At $5,000 Capital:** Infrastructure eats over 50% of the gross profit. The net annualized return drops to ~2.3%—meaning this highly successful bot would actually underperform a passive dividend ETF on a small account. 
* **At $25,000 Capital:** The unit economics flip. Fixed costs become a negligible drag. The bot nets ~$5,988, stabilizing at a highly viable **5.5% net annualized return**.
* **At $200,000 Capital:** The system reaches true institutional scale, generating ~$54,288 in net profit at **6.2% net annualized return**.

**Conclusion:** The mathematical logic and risk-management parameters of Glean Harvester are highly robust. However, unit economics dictate this is an institutional-scale tool. It is structurally unsound to run fully automated market-making or reversion bots on accounts under $20,000 due to the "Fixed Cost Trap."

## 🚀 How to Run Locally
1. Clone this repository.
2. Install the requirements: `pip install backtrader yfinance pandas matplotlib`
3. Run the harvester: `python glean-harvester-bot.py`
