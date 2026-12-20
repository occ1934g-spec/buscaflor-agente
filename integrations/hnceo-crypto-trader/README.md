# HNCEO HQ Binance Crypto Trader

**Paper-only implementation. Live order execution is intentionally absent.**

## Defaults
- Binance Spot public market data; BTC/USDT, ETH/USDT, SOL/USDT.
- 15m entries with a synchronized 1h trend filter.
- $100 simulated equity; 70% max deployable capital.
- 0.5% equity risk budget per position; 2% daily stop; 8% peak drawdown stop.
- Maximum two open simulated positions; no leverage, shorts, withdrawals, or exchange credentials.

## Setup
Python 3.11+
```bash
cd integrations/hnceo-crypto-trader
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Fetch history and backtest
```bash
python -m trader.cli fetch --symbol BTC/USDT --days 365
python -m trader.cli backtest --symbol BTC/USDT --data data/BTC_USDT_15m.csv --hourly data/BTC_USDT_1h.csv
```
Repeat for ETH and SOL. Backtest is per-symbol in this initial release; do not sum individual returns as if capital were independent.

## Run paper mode
```bash
python -m trader.cli paper --symbols BTC/USDT,ETH/USDT,SOL/USDT
```
Paper mode reads public Binance candles and writes simulated positions and events to local JSON/CSV. It never sends exchange orders.

## Signal
- 1h EMA20 > EMA50 trend gate, mapped to 15m candle timestamps without future data.
- 15m EMA20 > EMA50, RSI(14) 50–68, positive MACD histogram, volume above 20-bar average.
- Stop distance 2 x ATR(14); exit on stop, EMA trend reversal, or 3 x ATR trailing stop.
- Signals only use fully closed candles.

## Validation gates
Before considering any live integration (not included here):
1. Use at least 12 months covering rising, falling and sideways markets.
2. Chronological train/validation/test partitions; no tuning on the final holdout.
3. Walk-forward tests and parameter sensitivity checks.
4. Include fees, spread and conservative slippage; test exchange minimum notional/precision.
5. Compare to buy-and-hold and cash benchmarks.
6. Seek >=100 closed trades, positive net expectancy, profit factor >1.2 and max drawdown <8% on untouched out-of-sample data.
7. Paper trade at least 30 days and 100 signals; reconcile simulated fills.
8. If any gate fails, stay paper-only.

These are research thresholds, not forecasts or guarantees. A $100 account may be uneconomic after fees/minimum order sizes. The $1,000/week target is not a reasonable expectation from $100; do not increase risk to chase it.
