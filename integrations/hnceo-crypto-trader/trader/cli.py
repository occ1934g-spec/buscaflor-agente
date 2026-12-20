import argparse
import pandas as pd
from .binance_data import fetch_history
from .backtest import run
from .paper import run as run_paper

def main():
    p=argparse.ArgumentParser("HNCEO HQ Binance paper trader")
    sub=p.add_subparsers(dest="cmd",required=True)
    f=sub.add_parser("fetch"); f.add_argument("--symbol",required=True); f.add_argument("--days",type=int,default=365)
    b=sub.add_parser("backtest"); b.add_argument("--symbol",required=True); b.add_argument("--data",required=True); b.add_argument("--hourly",required=True)
    q=sub.add_parser("paper"); q.add_argument("--symbols",default="BTC/USDT,ETH/USDT,SOL/USDT")
    a=p.parse_args()
    if a.cmd=="fetch":
        base=a.symbol.replace("/","_")
        for tf in ("15m","1h"):
            out=f"data/{base}_{tf}.csv"
            d=fetch_history(a.symbol,tf,a.days,out); print(out,len(d))
    elif a.cmd=="backtest":
        d15=pd.read_csv(a.data,parse_dates=["timestamp"]); d1=pd.read_csv(a.hourly,parse_dates=["timestamp"])
        r=run(d15,d1)
        for k in ("initial","final","return_pct","trades","win_rate_pct","profit_factor","max_drawdown_pct"): print(k,r[k])
        r["trades_df"].to_csv(f"{a.symbol.replace('/','_')}_trades.csv",index=False)
        r["equity_df"].to_csv(f"{a.symbol.replace('/','_')}_equity.csv",index=False)
    else:
        run_paper(tuple(a.symbols.split(",")))
if __name__=="__main__": main()
