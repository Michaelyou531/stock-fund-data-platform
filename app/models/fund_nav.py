from sqlalchemy import Column, Integer, String, Float
from app.database import Base


class FundNav(Base):
    __tablename__ = "fund_nav"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    fund_code = Column(String(20), index=True, nullable=False)
    ann_date = Column(String(20), nullable=True)
    nav_date = Column(String(20), index=True, nullable=False)

    unit_nav = Column(Float, nullable=True)
    accum_nav = Column(Float, nullable=True)
    accum_div = Column(Float, nullable=True)
    net_asset = Column(Float, nullable=True)
    total_netasset = Column(Float, nullable=True)
    adj_nav = Column(Float, nullable=True)

    source = Column(String(20), nullable=True)