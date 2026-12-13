# NEURAL PAPER feature pack

This repository keeps Freqtrade in simulation mode. The configuration must retain
`"dry_run": true`. Do not add exchange API trading keys for this PAPER deployment.

## Included
- `NeuralMultiTFPaper`: rule-based 5m strategy with 15m, 1h and 4h trend confirmation,
  EMA, RSI, ADX, ATR and rolling VWAP.
- Freqtrade's native backtesting, hyperopt, trade history, protections and FreqUI.
- `user_data/tools/market_microstructure.py`: optional public Binance spot order-book
  and recent-trade logger. It is separate from the strategy and never places orders.

## Select the advanced strategy
The deployment config now selects `NeuralMultiTFPaper`. Render will rebuild after
the GitHub commit. Check the build and runtime logs before starting PAPER mode.

## Backtesting
After downloading historical data for the configured pair/timeframes, run:
```bash
freqtrade download-data --config user_data/config.json --timeframes 5m 15m 1h 4h
freqtrade backtesting --config user_data/config.json --strategy NeuralMultiTFPaper
```

## Optional microstructure logger
Run separately (not as a second Render web process):
```bash
python user_data/tools/market_microstructure.py
```
Environment options: `SYMBOL=BTC/USDT`, `POLL_SECONDS=5`,
`OUTPUT_FILE=user_data/data/microstructure.jsonl`.

The logger uses public spot endpoints. It is not a full futures DOM, does not identify
all hidden liquidity, and does not feed the strategy automatically. Render's local
filesystem can be ephemeral, so use persistent storage or download the JSONL file
before relying on it as a long-term journal.

## Important limits
- Multi-timeframe confirmation is deterministic indicator logic, not machine learning.
- No trained neural network, external-news classifier, automatic learning loop,
  voice alerting, or custom NEURAL dashboard is included yet.
- FreqUI remains the official Freqtrade interface.
- Validate with backtesting and extended dry-run before considering any live use.
