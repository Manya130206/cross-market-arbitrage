def spread_bps(nse, bse):
    mid = (nse + bse) / 2
    return ((bse - nse) / mid) * 10000 if mid else 0

def net_spread(raw, tx_cost):
    return abs(raw) - 2 * tx_cost

def direction(raw):
    return "BUY NSE / SELL BSE" if raw > 0 else "BUY BSE / SELL NSE"

def generate_signal(nse, bse, tx_cost, min_net):
    raw = spread_bps(nse, bse)
    net = net_spread(raw, tx_cost)

    return {
        "raw": raw,
        "net": net,
        "signal": net > min_net,
        "direction": direction(raw)
    }