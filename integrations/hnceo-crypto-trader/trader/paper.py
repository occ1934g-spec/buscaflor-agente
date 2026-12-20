import json, time
from pathlib import Path
import pandas as pd
from config import Config
from .binance_data import latest_closed
from .strategy import indicators, add_hourly_filter, is_entry
from .risk import Risk

STATE = Path("runtime/paper_state.json")
EVENTS = Path("runtime/paper_events.csv")

def run(symbols, cfg=Config(), poll_seconds=60):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    cash, positions = cfg.initial_equity, {}
    risk = Risk(cfg.initial_equity, cfg.risk_per_trade, cfg.daily_loss_limit, cfg.max_drawdown)
    seen = {}
    print("PAPER ONLY — public Binance data; no order endpoints or API keys are used.")
    while True:
        prices, frames = {}, {}
        for s in symbols:
            m15 = latest_closed(s, "15m", 180)
            h1 = latest_closed(s, "1h", 120)
            if len(m15) < 60 or len(h1) < 55:
                continue
            frames[s] = add_hourly_filter(m15, h1).dropna()
            prices[s] = float(m15.iloc[-1].close)
        equity = cash + sum(p["qty"]*prices.get(s,p["entry"]) for s,p in positions.items())
        if not risk.mark(equity):
            print("CIRCUIT BREAKER — halted. Manual review required.")
            break
        for s, f in frames.items():
            if f.empty: continue
            row = f.iloc[-1]
            stamp = str(row.timestamp)
            if seen.get(s) == stamp: continue
            seen[s] = stamp
            if s in positions:
                p = positions[s]
                p["peak"] = max(p["peak"], float(row.high))
                p["stop"] = max(p["stop"], p["peak"]-cfg.atr_trail_multiple*float(row.atr))
                if float(row.low) <= p["stop"] or row.ema20 < row.ema50:
                    stop_hit = float(row.low) <= p["stop"]
                    fill = (p["stop"] if stop_hit else float(row.close))*(1-cfg.slippage_rate)
                    gross = p["qty"]*fill
                    fee = gross*cfg.fee_rate
                    cash += gross-fee
                    _log({"time":stamp,"symbol":s,"side":"SELL_SIM","price":fill,"qty":p["qty"],"fee":fee,
                          "reason":"stop" if stop_hit else "trend_exit"})
                    del positions[s]
            elif len(positions) < cfg.max_positions and is_entry(row):
                px = float(row.close)*(1+cfg.slippage_rate)
                stop = px-cfg.atr_stop_multiple*float(row.atr)
                eq = cash + sum(p["qty"]*prices.get(k,p["entry"]) for k,p in positions.items())
                qty = risk.quantity(eq,cash,px,stop,cfg.deployable_fraction)
                notional = qty*px
                cost = notional*(1+cfg.fee_rate)
                if notional >= cfg.min_notional and cost <= cash:
                    fee=notional*cfg.fee_rate
                    cash-=cost
                    positions[s]={"qty":qty,"entry":px,"stop":stop,"peak":px}
                    _log({"time":stamp,"symbol":s,"side":"BUY_SIM","price":px,"qty":qty,"fee":fee})
        snapshot={"cash":cash,"equity":cash+sum(p["qty"]*prices.get(s,p["entry"]) for s,p in positions.items()),
                  "positions":positions,"halted":risk.halted,"mode":"paper"}
        STATE.write_text(json.dumps(snapshot,indent=2),encoding="utf-8")
        print(snapshot)
        time.sleep(poll_seconds)

def _log(event):
    pd.DataFrame([event]).to_csv(EVENTS,index=False,mode="a",header=not EVENTS.exists())
