class Portfolio:
    def __init__(self):
        self.trades = []

    def add_trade(self, trade):
        self.trades.append(trade)

    def summary(self):
        total = sum(t["net_pnl"] for t in self.trades)
        return total