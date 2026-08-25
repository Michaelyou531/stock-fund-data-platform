from sqlalchemy import Column, Integer, String, Float
from app.database import Base


class StockRealtimeSnapshot(Base):
    __tablename__ = "stock_realtime_snapshot"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    ts_code = Column(String(20), index=True, nullable=False)
    name = Column(String(50), nullable=True)

    trade_date = Column(String(8), nullable=True)
    trade_time = Column(String(16), nullable=True)

    open_price = Column(Float, nullable=True)
    pre_close = Column(Float, nullable=True)
    price = Column(Float, nullable=True)
    high_price = Column(Float, nullable=True)
    low_price = Column(Float, nullable=True)

    bid_price = Column(Float, nullable=True)
    ask_price = Column(Float, nullable=True)

    volume = Column(Float, nullable=True)
    amount = Column(Float, nullable=True)

    b1_v = Column(Float, nullable=True)
    b1_p = Column(Float, nullable=True)
    b2_v = Column(Float, nullable=True)
    b2_p = Column(Float, nullable=True)
    b3_v = Column(Float, nullable=True)
    b3_p = Column(Float, nullable=True)
    b4_v = Column(Float, nullable=True)
    b4_p = Column(Float, nullable=True)
    b5_v = Column(Float, nullable=True)
    b5_p = Column(Float, nullable=True)

    a1_v = Column(Float, nullable=True)
    a1_p = Column(Float, nullable=True)
    a2_v = Column(Float, nullable=True)
    a2_p = Column(Float, nullable=True)
    a3_v = Column(Float, nullable=True)
    a3_p = Column(Float, nullable=True)
    a4_v = Column(Float, nullable=True)
    a4_p = Column(Float, nullable=True)
    a5_v = Column(Float, nullable=True)
    a5_p = Column(Float, nullable=True)