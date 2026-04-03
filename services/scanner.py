from core.strategy import generate_signal
from core.engine import execute_trade

def scan_market(prices, tx_cost, min_net, qty):
    trades = []

    for stock, p in prices.items():
        if p is None:
            continue

        signal = generate_signal(p["nse"], p["bse"], tx_cost, min_net)
        trade = execute_trade(stock, p["nse"], p["bse"], signal, qty, tx_cost)

        if trade:
            trades.append(trade)

    return trades