import pandas as pd
from config import Config
from .strategy import indicators, add_hourly_filter, is_entry
from .risk import Risk

def run(raw15, raw1h, cfg=Config()):
    x = add_hourly_filter(raw15, raw1h).dropna().reset_index(drop=True)
    cash, qty, entry, stop, peak = cfg.initial_equity, 0.0, 0.0, 0.0, 0.0
    risk = Risk(cfg.initial_equity, cfg.risk_per_trade, cfg.daily_loss_limit, cfg.max_drawdown)
    trades, curve = [], []
    current_day = None
    for _, r in x.iterrows():
        day = r.timestamp.date()
        equity_before = cash + qty * float(r.close)
        risk.mark(equity_before, new_day=(current_day is not None and day != current_day))
        current_day = day
        px, atr = float(r.close), float(r.atr)
        if qty:
            peak = max(peak, float(r.high))
            stop = max(stop, peak - cfg.atr_trail_multiple*atr)
            reason = None
            if float(r.low) <= stop:
                fill, reason = stop*(1-cfg.slippage_rate), "stop"
            elif r.ema20 < r.ema50:
                fill, reason = px*(1-cfg.slippage_rate), "trend_exit"
            if reason:
                gross = qty*fill
                fee = gross*cfg.fee_rate
                cash += gross-fee
                pnl = (fill-entry)*qty - fee - (entry*qty*cfg.fee_rate)
                trades.append({"timestamp":r.timestamp,"entry":entry,"exit":fill,"qty":qty,"net_pnl":pnl,"reason":reason})
                qty, entry, stop, peak = 0.0, 0.0, 0.0, 0.0
        equity = cash + qty*px
        risk.mark(equity)
        if qty == 0 and not risk.halted and is_entry(r):
            buy = px*(1+cfg.slippage_rate)
            proposed_stop = buy - cfg.atr_stop_multiple*atr
            size = risk.quantity(equity, cash, buy, proposed_stop, cfg.deployable_fraction)
            notional = size*buy
            cost = notional*(1+cfg.fee_rate)
            if notional >= cfg.min_notional and cost <= cash:
                cash -= cost
                qty, entry, stop, peak = size, buy, proposed_stop, buy
        curve.append({"timestamp":r.timestamp,"equity":cash+qty*px})
    if qty:
        px = float(x.iloc[-1].close)*(1-cfg.slippage_rate)
        gross = qty*px
        fee = gross*cfg.fee_rate
        cash += gross-fee
        trades.append({"timestamp":x.iloc[-1].timestamp,"entry":entry,"exit":px,"qty":qty,
                       "net_pnl":(px-entry)*qty-fee-entry*qty*cfg.fee_rate,"reason":"end"})
    t = pd.DataFrame(trades)
    c = pd.DataFrame(curve)
    gp = t.loc[t.net_pnl>0,"net_pnl"].sum() if len(t) else 0
    gl = -t.loc[t.net_pnl<0,"net_pnl"].sum() if len(t) else 0
    peak_curve = c.equity.cummax() if len(c) else pd.Series([cfg.initial_equity])
    return {"initial":cfg.initial_equity,"final":cash,"return_pct":(cash/cfg.initial_equity-1)*100,
            "trades":len(t),"win_rate_pct":(t.net_pnl.gt(0).mean()*100 if len(t) else 0),
            "profit_factor":(gp/gl if gl else None),
            "max_drawdown_pct":(((c.equity/peak_curve)-1).min()*100 if len(c) else 0),
            "trades_df":t,"equity_df":c}
