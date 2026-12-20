from trader.risk import Risk

def test_risk_budget_and_cash_cap():
    r=Risk(100)
    q=r.quantity(100,100,100,98)
    assert q*2 <= .5 + 1e-9
    assert q*100 <= 70 + 1e-9

def test_drawdown_halts():
    r=Risk(100)
    assert r.mark(100)
    assert not r.mark(91)
