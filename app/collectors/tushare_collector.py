import tushare as ts
from app.config import settings
from app.collectors.normalizers import (
    normalize_stock_basic_from_tushare,
    normalize_realtime_quote_from_tushare,
    normalize_stock_daily_from_tushare,
)
from app.utils.stock_code import normalize_symbol_to_ts_code

def get_tushare_pro():
    if not settings.TUSHARE_TOKEN:
        raise ValueError("未配置 TUSHARE_TOKEN")
    ts.set_token(settings.TUSHARE_TOKEN)
    return ts.pro_api()


def fetch_stock_basic_from_tushare(symbol: str):
    try:
        pro = get_tushare_pro()
        basic_df = pro.stock_basic(
            exchange="",
            list_status="L",
            fields="ts_code,symbol,name,area,industry,market,list_date"
        )

        matched = basic_df[basic_df["symbol"] == symbol]
        if matched.empty:
            return []

        result = []
        for _, row in matched.iterrows():
            result.append(normalize_stock_basic_from_tushare(row.to_dict()))

        return result

    except Exception as e:
        return {"error": str(e)}


def fetch_realtime_quote_from_tushare(ts_codes: str, src: str = "sina"):
    try:
        ts.set_token(settings.TUSHARE_TOKEN)
        df = ts.realtime_quote(ts_code=ts_codes, src=src)

        if df is None or df.empty:
            return []

        result = []
        for _, row in df.iterrows():
            result.append(normalize_realtime_quote_from_tushare(row.to_dict()))

        return result

    except Exception as e:
        return {"error": str(e)}

def fetch_stock_daily_from_tushare(symbol: str, start_date: str = None, end_date: str = None):
    try:
        ts_code = normalize_symbol_to_ts_code(symbol)
        pro = get_tushare_pro()

        df = pro.daily(
            ts_code=ts_code,
            start_date=start_date,
            end_date=end_date,
            fields="ts_code,trade_date,open,high,low,close,pre_close,change,pct_chg,vol,amount"
        )

        if df is None or df.empty:
            return []

        result = []
        for _, row in df.iterrows():
            result.append(normalize_stock_daily_from_tushare(row.to_dict()))

        return result

    except Exception as e:
        return {"error": str(e)}