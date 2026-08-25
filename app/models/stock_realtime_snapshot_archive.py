from sqlalchemy import Column, Integer, String, Float
from app.database import Base


class StockRealtimeSnapshotArchive(Base):
    __tablename__ = "stock_realtime_snapshot_archive"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    ts_code = Column(String(20), index=True, nullable=False)
    name = Column(String(50), nullable=True)

    trade_date = Column(String(8), index=True, nullable=True)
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

    source = Column(String(20), nullable=True)