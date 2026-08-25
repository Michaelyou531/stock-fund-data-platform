import time
from datetime import datetime, timedelta

from app.database import SessionLocal
from app.models.stock_basic_info import StockBasicInfo

from app.services.stock_service import (
    save_stock_daily_info,
)


def run_batch_fetch(
    max_stock_count=100,
    days=30,
    sleep_seconds=0.5,
    industry=None,
):
    db = SessionLocal()

    try:
        print("开始读取股票列表...")

        query = db.query(StockBasicInfo)

        if industry:
            query = query.filter(
                StockBasicInfo.industry.like(f"%{industry}%")
            )

        stocks = (
            query
            .limit(max_stock_count)
            .all()
        )

        print(f"共读取 {len(stocks)} 只股票")

        end_date = datetime.now().strftime("%Y%m%d")

        start_date = (
            datetime.now() - timedelta(days=days)
        ).strftime("%Y%m%d")

        for index, stock in enumerate(stocks, start=1):

            print(
                f"[{index}/{len(stocks)}] "
                f"正在采集 {stock.ts_code} {stock.name}"
            )

            try:
                result = save_stock_daily_info(
                    symbol=stock.symbol,
                    start_date=start_date,
                    end_date=end_date,
                )

                print(
                    f"采集完成："
                    f"{result.get('count', 0)} 条数据"
                )

            except Exception as e:
                print(
                    f"采集失败：{stock.ts_code} "
                    f"{str(e)}"
                )

            time.sleep(sleep_seconds)

        print("批量采集完成")

    finally:
        db.close()


if __name__ == "__main__":
    run_batch_fetch()