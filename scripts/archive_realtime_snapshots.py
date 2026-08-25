import time
from datetime import datetime, timedelta

from app.config import settings
from app.database import SessionLocal
from app.models.stock_realtime_snapshot import StockRealtimeSnapshot
from app.models.stock_realtime_snapshot_archive import StockRealtimeSnapshotArchive


ARCHIVE_INTERVAL_SECONDS = 3600  # 每小时执行一次归档


def get_archive_before_date():
    """
    根据配置计算归档日期。
    例如 HOT_DATA_KEEP_DAYS=3，则归档 3 天以前的实时快照。
    返回格式：YYYYMMDD
    """
    keep_days = settings.HOT_DATA_KEEP_DAYS
    target_date = datetime.now() - timedelta(days=keep_days)
    return target_date.strftime("%Y%m%d")


def archive_snapshots():
    archive_before_date = get_archive_before_date()
    db = SessionLocal()

    try:
        rows = (
            db.query(StockRealtimeSnapshot)
            .filter(StockRealtimeSnapshot.trade_date < archive_before_date)
            .all()
        )

        if not rows:
            print(f"没有需要归档的快照数据，归档阈值日期：{archive_before_date}")
            return

        archive_count = 0

        for row in rows:
            archive_row = StockRealtimeSnapshotArchive(
                ts_code=row.ts_code,
                name=row.name,
                trade_date=row.trade_date,
                trade_time=row.trade_time,
                open_price=row.open_price,
                pre_close=row.pre_close,
                price=row.price,
                high_price=row.high_price,
                low_price=row.low_price,
                bid_price=row.bid_price,
                ask_price=row.ask_price,
                volume=row.volume,
                amount=row.amount,
                source="archive",
            )

            db.add(archive_row)
            db.delete(row)
            archive_count += 1

        db.commit()
        print(f"归档完成，共迁移 {archive_count} 条快照数据，归档阈值日期：{archive_before_date}")

    except Exception as e:
        db.rollback()
        print("归档失败：", str(e))

    finally:
        db.close()


def run_once():
    archive_snapshots()


def run_forever():
    print("自动归档任务已启动")
    while True:
        archive_snapshots()
        time.sleep(ARCHIVE_INTERVAL_SECONDS)


if __name__ == "__main__":
    # 调试阶段，计划先用 run_once()
    # 后期记得改成 run_forever()
    # run_once()
    run_forever()
