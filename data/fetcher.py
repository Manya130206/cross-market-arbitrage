import yfinance as yf

def fetch_live(stocks):
    nse = [s + ".NS" for s in stocks]
    bse = [s + ".BO" for s in stocks]

    raw = yf.download(
        tickers=nse + bse,
        period="1d",
        interval="1m",
        group_by="ticker",
        progress=False
    )

    prices = {}
    for s in stocks:
        try:
            prices[s] = {
                "nse": float(raw[s + ".NS"]["Close"].dropna().iloc[-1]),
                "bse": float(raw[s + ".BO"]["Close"].dropna().iloc[-1]),
            }
        except:
            prices[s] = None

    return prices