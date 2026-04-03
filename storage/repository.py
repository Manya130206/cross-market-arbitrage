from storage.db import get_session
from storage.models import TradeORM
from datetime import datetime

def save_trade(trade):
    """Save trade to database"""
    session = get_session()
    
    try:
        obj = TradeORM(
            time=datetime.now(),
            stock=trade["stock"],
            nse_price=trade["nse_price"],
            bse_price=trade["bse_price"],
            spread_bps=trade["spread_bps"],
            net_bps=trade["net_bps"],
            direction=trade["direction"],
            qty=trade["qty"],
            gross_pnl=trade["gross_pnl"],
            tx_cost=trade["tx_cost"],
            net_pnl=trade["net_pnl"]
        )
        
        session.add(obj)
        session.commit()
        return obj.id
    except Exception as e:
        session.rollback()
        print(f"Error saving trade: {e}")
        return None
    finally:
        session.close()