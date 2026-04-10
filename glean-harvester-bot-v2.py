import backtrader as bt
import yfinance as yf
import pandas as pd

class RubberBandStrategy(bt.Strategy):
    params = (
        ('bollinger_period', 20),
        ('bollinger_dev', 2.0),
        ('rsi_period', 14),        # Standard RSI lookback
        ('rsi_oversold', 40),      # The "panic" threshold
        ('time_stop_days', 15),    # Maximum days to hold a dead trade
    )

    def __init__(self):
        # Calculate Bollinger Bands
        self.bband = bt.indicators.BollingerBands(
            self.data.close, 
            period=self.params.bollinger_period, 
            devfactor=self.params.bollinger_dev
        )
        
        # Calculate Relative Strength Index (RSI)
        self.rsi = bt.indicators.RSI(
            self.data.close,
            period=self.params.rsi_period
        )
        
        # Variable to remember what day we bought the stock
        self.buy_bar = 0

    def next(self):
        if not self.position:
            # BUY: Price is below the lower band AND RSI confirms it is oversold
            if self.data.close[0] < self.bband.bot[0] and self.rsi[0] < self.params.rsi_oversold:
                self.buy()
                self.buy_bar = len(self) # Record the exact bar/day we executed the buy
        else:
            # Calculate how many days we have been stuck in this trade
            days_in_trade = len(self) - self.buy_bar
            
            # SELL: Price snapped back to the moving average OR we hit our 10-day limit
            if self.data.close[0] >= self.bband.mid[0] or days_in_trade >= self.params.time_stop_days:
                self.close()

# 1. Initialize the backtesting engine
print("Initializing Glean Harvester v2.0 (RSI + Time Stop)...")
cerebro = bt.Cerebro()
cerebro.addstrategy(RubberBandStrategy)

# 2. The Data Engine
print("Downloading data from Yahoo Finance. Please wait...")
raw_data = yf.download('XIC.TO', start='2022-01-01', end='2026-01-01')

# Flatten the new yfinance data format
if isinstance(raw_data.columns, pd.MultiIndex):
    raw_data.columns = raw_data.columns.get_level_values(0)

print("Data successfully downloaded! Formatting for the backtester...")

if raw_data.empty:
    print("Error: Yahoo Finance returned empty data.")
else:
    data = bt.feeds.PandasData(dataname=raw_data)
    cerebro.adddata(data)

    # 3. Account Setup
    cerebro.broker.setcash(5000.0)
    cerebro.addsizer(bt.sizers.PercentSizer, percents=95) 

    # 4. Friction Modeling
    cerebro.broker.setcommission(commission=0.0035, margin=False, mult=1.0, name='ECN_Fee')
    cerebro.broker.set_slippage_perc(0.0005)

    # 5. Execute & Analyze
    cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name='trade_stats')
    
    print('Starting Portfolio Value: $%.2f' % cerebro.broker.getvalue())
    print("Running the simulation...")
    
    # Save the results of the run into a variable
    results = cerebro.run()
    strategy_instance = results[0]
    
    print('Final Portfolio Value: $%.2f' % cerebro.broker.getvalue())
    
    # Extract and format the Trade Stats
    stats = strategy_instance.analyzers.trade_stats.get_analysis()
    print("\n=== V3 TRADE STATISTICS ===")
    print(f"Total Completed Trades: {stats.total.closed}")
    print(f"Winning Trades: {stats.won.total}")
    print(f"Losing Trades: {stats.lost.total}")
    print(f"Average Hold Time (Winners): {stats.len.won.average:.1f} days")
    print(f"Average Hold Time (Losers): {stats.len.lost.average:.1f} days")
    print("===========================\n")
    
    print("Attempting to generate the chart...")
    cerebro.plot()
    print('Final Portfolio Value: $%.2f' % cerebro.broker.getvalue())
    
    print("Attempting to generate the chart...")
    cerebro.plot()