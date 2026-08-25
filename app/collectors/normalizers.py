from app.utils.stock_code import normalize_symbol_to_ts_code, normalize_ts_code_to_symbol


def normalize_stock_basic_from_tushare(row: dict) -> dict:
    return {
        "ts_code": str(row.get("ts_code")) if row.get("ts_code") is not None else None,
        "symbol": str(row.get("symbol")) if row.get("symbol") is not None else None,
        "name": row.get("name"),
        "area": row.get("area"),
        "industry": row.get("industry"),
        "market": row.get("market"),
        "list_date": str(row.get("list_date")) if row.get("list_date") is not None else None,
        "source": "tushare",
    }


def normalize_stock_basic_from_akshare(symbol: str, info: dict) -> dict:
    list_date = info.get("上市时间")
    if list_date is not None:
        list_date = str(list_date)

    return {
        "ts_code": normalize_symbol_to_ts_code(symbol),
        "symbol": symbol,
        "name": info.get("股票简称"),
        "area": None,
        "industry": None,
        "market": info.get("上市板块"),
        "list_date": list_date,
        "source": "akshare",
    }


def normalize_realtime_quote_from_tushare(row: dict) -> dict:
    ts_code = row.get("TS_CODE") or row.get("ts_code")

    return {
        "ts_code": ts_code,
        "symbol": normalize_ts_code_to_symbol(ts_code) if ts_code else None,
        "name": row.get("NAME") or row.get("name"),
        "trade_date": str(row.get("DATE") or row.get("trade_date")) if (row.get("DATE") or row.get("trade_date")) is not None else None,
        "trade_time": row.get("TIME") or row.get("trade_time"),
        "open": row.get("OPEN") if row.get("OPEN") is not None else row.get("open"),
        "pre_close": row.get("PRE_CLOSE") if row.get("PRE_CLOSE") is not None else row.get("pre_close"),
        "price": row.get("PRICE") if row.get("PRICE") is not None else row.get("price"),
        "high": row.get("HIGH") if row.get("HIGH") is not None else row.get("high"),
        "low": row.get("LOW") if row.get("LOW") is not None else row.get("low"),
        "bid": row.get("BID") if row.get("BID") is not None else row.get("bid"),
        "ask": row.get("ASK") if row.get("ASK") is not None else row.get("ask"),
        "volume": row.get("VOLUME") if row.get("VOLUME") is not None else row.get("volume"),
        "amount": row.get("AMOUNT") if row.get("AMOUNT") is not None else row.get("amount"),
        "source": "tushare",
    }


def normalize_stock_daily_from_tushare(row: dict) -> dict:
    ts_code = row.get("ts_code")

    return {
        "ts_code": str(ts_code) if ts_code is not None else None,
        "symbol": normalize_ts_code_to_symbol(ts_code) if ts_code else None,
        "trade_date": str(row.get("trade_date")) if row.get("trade_date") is not None else None,
        "open": row.get("open"),
        "high": row.get("high"),
        "low": row.get("low"),
        "close": row.get("close"),
        "pre_close": row.get("pre_close"),
        "change": row.get("change"),
        "pct_chg": row.get("pct_chg"),
        "vol": row.get("vol"),
        "amount": row.get("amount"),
        "source": "tushare",
    }


def normalize_stock_daily_from_akshare(symbol: str, row: dict) -> dict:
    # Common daily schema: volume is in lots (手), and amount is in CNY thousands (千元).
    return {
        "ts_code": normalize_symbol_to_ts_code(symbol),
        "symbol": symbol,
        "trade_date": str(row.get("日期")).replace("-", "") if row.get("日期") is not None else None,
        "open": row.get("开盘"),
        "high": row.get("最高"),
        "low": row.get("最低"),
        "close": row.get("收盘"),
        "pre_close": None,
        "change": row.get("涨跌额"),
        "pct_chg": row.get("涨跌幅"),
        "vol": row.get("成交量"),
        "amount": row.get("成交额") / 1000 if row.get("成交额") is not None else None,
        "source": "akshare",
    }
