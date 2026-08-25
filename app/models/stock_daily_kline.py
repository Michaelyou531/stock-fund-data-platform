from sqlalchemy import Column, Integer, String, Float
from app.database import Base


class StockDailyKline(Base):
    __tablename__ = "stock_daily_kline"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    ts_code = Column(String(20), index=True, nullable=False)
    symbol = Column(String(10), index=True, nullable=False)
    trade_date = Column(String(20), index=True, nullable=False)

    open = Column(Float, nullable=True)
    high = Column(Float, nullable=True)
    low = Column(Float, nullable=True)
    close = Column(Float, nullable=True)
    pre_close = Column(Float, nullable=True)
    change = Column(Float, nullable=True)
    pct_chg = Column(Float, nullable=True)
    vol = Column(Float, nullable=True)
    amount = Column(Float, nullable=True)

    source = Column(String(20), nullable=True)