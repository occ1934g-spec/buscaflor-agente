import numpy as np
import pandas as pd

def indicators(frame):
    x = frame.copy()
    c = x.close
    x["ema20"] = c.ewm(span=20, adjust=False).mean()
    x["ema50"] = c.ewm(span=50, adjust=False).mean()
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    rs = up / dn.replace(0, np.nan)
    x["rsi"] = 100 - 100 / (1 + rs)
    macd = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    x["macd_hist"] = macd - macd.ewm(span=9, adjust=False).mean()
    prev = c.shift()
    tr = pd.concat([x.high-x.low, (x.high-prev).abs(), (x.low-prev).abs()], axis=1).max(axis=1)
    x["atr"] = tr.ewm(alpha=1/14, adjust=False).mean()
    x["vol_sma20"] = x.volume.rolling(20).mean()
    return x

def add_hourly_filter(m15, h1):
    """Map last fully closed hourly trend to each 15m candle; never look ahead."""
    a = indicators(m15).sort_values("timestamp").copy()
    b = indicators(h1).sort_values("timestamp").copy()
    b["hourly_bull"] = b.ema20 > b.ema50
    # Timestamp is candle-open; only make an hourly candle available after its close.
    b["available_at"] = b.timestamp + pd.Timedelta(hours=1)
    a["available_at"] = a.timestamp
    out = pd.merge_asof(a.sort_values("available_at"), b[["available_at","hourly_bull"]].sort_values("available_at"),
                        on="available_at", direction="backward")
    return out

def is_entry(row):
    cols = ["ema20","ema50","rsi","macd_hist","atr","vol_sma20","hourly_bull"]
    if any(pd.isna(row.get(k)) for k in cols):
        return False
    return bool(row.hourly_bull and row.ema20 > row.ema50 and 50 <= row.rsi <= 68
                and row.macd_hist > 0 and row.volume > row.vol_sma20)
