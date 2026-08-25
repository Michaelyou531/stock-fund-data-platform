import os
import sqlite3

DB_PATH = "stock_system.db"

if not os.path.exists(DB_PATH):
    print(f"当前路径下没有找到数据库文件：{DB_PATH}")
    print("请先确认数据库文件位置，或者修改 inspect_db.py 里的 DB_PATH。")
    raise SystemExit(1)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

print("数据库文件：", os.path.abspath(DB_PATH))
print("\n一、当前数据库中的数据表：")

tables = cur.execute(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;"
).fetchall()

for table in tables:
    print("-", table[0])

print("\n二、核心数据表字段结构：")

target_tables = [
    "stock_basic_info",
    "stock_daily_kline",
    "stock_realtime_snapshot",
]

for table_name in target_tables:
    print(f"\n[{table_name}]")
    columns = cur.execute(f"PRAGMA table_info({table_name});").fetchall()

    if not columns:
        print("未找到该表")
        continue

    for col in columns:
        cid, name, col_type, notnull, default_value, pk = col
        pk_text = " 主键" if pk else ""
        print(f"{name:<20} {col_type:<15}{pk_text}")

conn.close()