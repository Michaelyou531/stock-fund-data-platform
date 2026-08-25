from app.database import Base, engine

from app.models.stock_realtime_snapshot import StockRealtimeSnapshot
from app.models.stock_basic_info import StockBasicInfo
from app.models.stock_daily_kline import StockDailyKline
from app.models.stock_realtime_snapshot_archive import StockRealtimeSnapshotArchive

from app.models.fund_basic_info import FundBasicInfo
from app.models.fund_nav import FundNav

def init_db():
    Base.metadata.create_all(bind=engine)
    print("数据库表已创建完成")


if __name__ == "__main__":
    init_db()