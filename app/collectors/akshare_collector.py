import akshare as ak
import pandas as pd
from app.collectors.normalizers import (
    normalize_stock_basic_from_akshare,
    normalize_stock_daily_from_akshare,
)


def fetch_stock_basic_from_akshare(symbol: str):
    try:
        df = ak.stock_individual_info_em(symbol=symbol)

        if not isinstance(df, pd.DataFrame) or df.empty:
            return []

        info = dict(zip(df["item"], df["value"]))

        return [normalize_stock_basic_from_akshare(symbol, info)]

    except Exception as e:
        return {"error": str(e)}

def fetch_stock_daily_from_akshare(symbol: str, start_date: str = None, end_date: str = None):
    try:
        df = ak.stock_zh_a_hist(
            symbol=symbol,
            period="daily",
            start_date=start_date if start_date else "20200101",
            end_date=end_date if end_date else "20261231",
            adjust=""
        )

        if not isinstance(df, pd.DataFrame) or df.empty:
            return []

        result = []
        for _, row in df.iterrows():
            result.append(normalize_stock_daily_from_akshare(symbol, row.to_dict()))

        return result

    except Exception as e:
        return {"error": str(e)}