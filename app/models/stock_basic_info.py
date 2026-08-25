from sqlalchemy import Column, Integer, String
from app.database import Base


class StockBasicInfo(Base):
    __tablename__ = "stock_basic_info"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    ts_code = Column(String(20), unique=True, index=True, nullable=False)
    symbol = Column(String(10), index=True, nullable=False)
    name = Column(String(50), nullable=True)
    area = Column(String(50), nullable=True)
    industry = Column(String(100), nullable=True)
    market = Column(String(50), nullable=True)
    list_date = Column(String(20), nullable=True)
    source = Column(String(20), nullable=True)