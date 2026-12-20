from dataclasses import dataclass

@dataclass(frozen=True)
class Config:
    initial_equity: float = 100.0
    deployable_fraction: float = 0.70
    risk_per_trade: float = 0.005
    daily_loss_limit: float = 0.02
    max_drawdown: float = 0.08
    max_positions: int = 2
    fee_rate: float = 0.001
    slippage_rate: float = 0.0005
    atr_stop_multiple: float = 2.0
    atr_trail_multiple: float = 3.0
    min_notional: float = 10.0
    symbols: tuple = ("BTC/USDT", "ETH/USDT", "SOL/USDT")
