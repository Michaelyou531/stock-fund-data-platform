from app.database import SessionLocal
from app.models.stock_basic_info import StockBasicInfo
from app.collectors.tushare_collector import get_tushare_pro


def save_all_stock_basic():
    db = SessionLocal()

    try:
        print("开始从 Tushare 获取股票基础信息...")

        pro = get_tushare_pro()
        df = pro.stock_basic(
            exchange="",
            list_status="L",
            fields="ts_code,symbol,name,area,industry,market,list_date"
        )

        if df is None or df.empty:
            print("未获取到股票基础信息")
            return

        saved_count = 0
        updated_count = 0

        for _, row in df.iterrows():
            ts_code = row.get("ts_code")

            if not ts_code:
                continue

            existing = (
                db.query(StockBasicInfo)
                .filter(StockBasicInfo.ts_code == ts_code)
                .first()
            )

            if existing:
                existing.symbol = row.get("symbol")
                existing.name = row.get("name")
                existing.area = row.get("area")
                existing.industry = row.get("industry")
                existing.market = row.get("market")
                existing.list_date = str(row.get("list_date")) if row.get("list_date") is not None else None
                existing.source = "tushare"
                updated_count += 1
            else:
                item = StockBasicInfo(
                    ts_code=row.get("ts_code"),
                    symbol=row.get("symbol"),
                    name=row.get("name"),
                    area=row.get("area"),
                    industry=row.get("industry"),
                    market=row.get("market"),
                    list_date=str(row.get("list_date")) if row.get("list_date") is not None else None,
                    source="tushare",
                )
                db.add(item)
                saved_count += 1

        db.commit()

        print("股票基础信息批量保存完成")
        print(f"新增：{saved_count} 条")
        print(f"更新：{updated_count} 条")
        print(f"总计：{len(df)} 条")

    except Exception as e:
        db.rollback()
        print("批量保存失败：", str(e))

    finally:
        db.close()


if __name__ == "__main__":
    save_all_stock_basic()