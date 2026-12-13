#!/usr/bin/env python3
"""
Optional public Binance spot microstructure logger.
Run separately from Freqtrade; it never submits orders.
Writes timestamped order-book imbalance and recent aggressor trade summaries
to JSONL. Local disk on free hosting may be ephemeral.
"""
import asyncio
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import ccxt.async_support as ccxt


async def main():
    symbol = os.getenv("SYMBOL", "BTC/USDT")
    interval = float(os.getenv("POLL_SECONDS", "5"))
    output = Path(os.getenv("OUTPUT_FILE", "user_data/data/microstructure.jsonl"))
    output.parent.mkdir(parents=True, exist_ok=True)
    exchange = ccxt.binance({"enableRateLimit": True})
    since = None
    try:
        while True:
            try:
                book, trades = await asyncio.gather(
                    exchange.fetch_order_book(symbol, limit=20),
                    exchange.fetch_trades(symbol, since=since, limit=100),
                )
                bids = sum(price * amount for price, amount in book["bids"][:10])
                asks = sum(price * amount for price, amount in book["asks"][:10])
                total = bids + asks
                signed = sum(
                    (1 if t.get("side") == "buy" else -1) * float(t.get("amount") or 0)
                    for t in trades
                )
                if trades:
                    since = max(int(t["timestamp"]) for t in trades) + 1
                row = {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "symbol": symbol,
                    "best_bid": book["bids"][0][0] if book["bids"] else None,
                    "best_ask": book["asks"][0][0] if book["asks"] else None,
                    "bid_notional_top10": bids,
                    "ask_notional_top10": asks,
                    "book_imbalance": (bids - asks) / total if total else 0,
                    "recent_trade_count": len(trades),
                    "aggressor_delta_base": signed,
                    "note": "Public spot market data; not a futures DOM or complete exchange tape",
                }
                with output.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(row) + "\n")
                print(json.dumps(row), flush=True)
            except Exception as exc:
                print(f"collector warning: {exc}", flush=True)
            await asyncio.sleep(interval)
    finally:
        await exchange.close()


if __name__ == "__main__":
    asyncio.run(main())
