from sqlalchemy import Column, Integer, Float, String, TIMESTAMP
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class TradeORM(Base):
    __tablename__ = "trades"

    id = Column(Integer, primary_key=True)
    time = Column(TIMESTAMP)
    stock = Column(String)
    nse_price = Column(Float)
    bse_price = Column(Float)
    spread_bps = Column(Float)
    net_bps = Column(Float)
    direction = Column(String)
    qty = Column(Integer)
    gross_pnl = Column(Float)
    tx_cost = Column(Float)
    net_pnl = Column(Float)