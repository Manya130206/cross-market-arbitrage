def execute_trade(stock, nse, bse, signal, qty, tx_cost):
    if not signal["signal"]:
        return None

    mid = (nse + bse) / 2
    gross = abs(bse - nse) * qty
    costs = (tx_cost * 2 / 10000) * mid * qty

    return {
        "stock": stock,
        "nse_price": nse,
        "bse_price": bse,
        "spread_bps": signal["raw"],
        "net_bps": signal["net"],
        "direction": signal["direction"],
        "qty": qty,
        "gross_pnl": gross,
        "tx_cost": costs,
        "net_pnl": gross - costs
    }