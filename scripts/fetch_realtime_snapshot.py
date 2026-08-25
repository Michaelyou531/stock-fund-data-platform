import time

from app.database import SessionLocal
from app.models.stock_realtime_snapshot import StockRealtimeSnapshot
from app.collectors.tushare_collector import fetch_realtime_quote_from_tushare


WATCH_LIST = "000001.SZ,600000.SH"


def save_snapshots(records):
    db = SessionLocal()
    try:
        for item in records:
            # 没有 ts_code 的脏数据直接跳过
            if not item.get("ts_code"):
                print("跳过无效快照：", item)
                continue

            row = StockRealtimeSnapshot(
                ts_code=item.get("ts_code"),
                name=item.get("name"),
                trade_date=item.get("trade_date"),
                trade_time=item.get("trade_time"),
                open_price=item.get("open"),
                pre_close=item.get("pre_close"),
                price=item.get("price"),
                high_price=item.get("high"),
                low_price=item.get("low"),
                bid_price=item.get("bid"),
                ask_price=item.get("ask"),
                volume=item.get("volume"),
                amount=item.get("amount"),

                # 当前统一结构里暂时没保留五档盘口
                b1_v=None,
                b1_p=None,
                b2_v=None,
                b2_p=None,
                b3_v=None,
                b3_p=None,
                b4_v=None,
                b4_p=None,
                b5_v=None,
                b5_p=None,
                a1_v=None,
                a1_p=None,
                a2_v=None,
                a2_p=None,
                a3_v=None,
                a3_p=None,
                a4_v=None,
                a4_p=None,
                a5_v=None,
                a5_p=None,
            )
            db.add(row)

        db.commit()
    except Exception as e:
        db.rollback()
        print("保存快照失败：", str(e))
        raise
    finally:
        db.close()


def main():
    print("实时采集启动...")

    while True:
        try:
            result = fetch_realtime_quote_from_tushare(WATCH_LIST, src="sina")

            if isinstance(result, dict) and result.get("error"):
                print("采集失败：", result["error"])

            elif isinstance(result, list) and result:
                save_snapshots(result)
                print(f"已保存 {len(result)} 条快照")

            else:
                print("本次未获取到数据")

        except Exception as e:
            print("程序异常：", str(e))

        time.sleep(5)


if __name__ == "__main__":
    main()