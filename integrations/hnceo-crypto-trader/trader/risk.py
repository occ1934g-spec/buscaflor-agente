from dataclasses import dataclass

@dataclass
class Risk:
    equity_start: float
    risk_fraction: float = 0.005
    daily_limit: float = 0.02
    drawdown_limit: float = 0.08
    peak: float = 0.0
    day_open: float = 0.0
    halted: bool = False

    def __post_init__(self):
        self.peak = self.equity_start
        self.day_open = self.equity_start

    def mark(self, equity, new_day=False):
        if new_day:
            self.day_open = equity
        self.peak = max(self.peak, equity)
        if equity <= self.day_open * (1-self.daily_limit) or equity <= self.peak * (1-self.drawdown_limit):
            self.halted = True
        return not self.halted

    def quantity(self, equity, cash, entry, stop, deployable=0.70):
        if self.halted or entry <= stop or stop <= 0:
            return 0.0
        by_risk = equity * self.risk_fraction / (entry-stop)
        by_cash = cash * deployable / entry
        return max(0.0, min(by_risk, by_cash))
