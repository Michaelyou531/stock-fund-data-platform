from sqlalchemy import Column, Integer, String, Float
from app.database import Base


class FundBasicInfo(Base):
    __tablename__ = "fund_basic_info"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    fund_code = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=True)
    management = Column(String(100), nullable=True)
    custodian = Column(String(100), nullable=True)
    fund_type = Column(String(50), nullable=True)
    found_date = Column(String(20), nullable=True)
    list_date = Column(String(20), nullable=True)
    issue_amount = Column(Float, nullable=True)
    invest_type = Column(String(50), nullable=True)
    status = Column(String(20), nullable=True)
    source = Column(String(20), nullable=True)