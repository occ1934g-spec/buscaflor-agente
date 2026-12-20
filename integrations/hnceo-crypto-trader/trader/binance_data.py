from datetime import datetime, timedelta, timezone
from pathlib import Path
import ccxt
import pandas as pd

def client():
    return ccxt.binance({"enableRateLimit": True, "options": {"defaultType": "spot"}})

def fetch_history(symbol, timeframe, days, out):
    ex = client()
    since = int((datetime.now(timezone.utc)-timedelta(days=days)).timestamp()*1000)
    rows = []
    while True:
        batch = ex.fetch_ohlcv(symbol, timeframe=timeframe, since=since, limit=1000)
        if not batch:
            break
        rows.extend(batch)
        since = batch[-1][0] + 1
        if len(batch) < 2 or since >= ex.milliseconds():
            break
    df = pd.DataFrame(rows, columns=["timestamp","open","high","low","close","volume"])
    df["timestamp"] = pd.to_datetime(df.timestamp, unit="ms", utc=True)
    df = df.drop_duplicates("timestamp").sort_values("timestamp")
    # Exclude current, still-forming candle.
    if len(df):
        interval_ms = ex.parse_timeframe(timeframe) * 1000
        now_ms = ex.milliseconds()
        last_open = int(df.timestamp.iloc[-1].timestamp()*1000)
        if last_open + interval_ms > now_ms:
            df = df.iloc[:-1]
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    return df

def latest_closed(symbol, timeframe="15m", limit=150):
    ex = client()
    rows = ex.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
    df = pd.DataFrame(rows, columns=["timestamp","open","high","low","close","volume"])
    df["timestamp"] = pd.to_datetime(df.timestamp, unit="ms", utc=True)
    if len(df):
        interval = ex.parse_timeframe(timeframe)
        now = pd.Timestamp.now(tz="UTC")
        if df.timestamp.iloc[-1] + pd.Timedelta(seconds=interval) > now:
            df = df.iloc[:-1]
    return df
