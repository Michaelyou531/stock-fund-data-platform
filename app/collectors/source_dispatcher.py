from app.collectors.tushare_collector import (
    fetch_stock_basic_from_tushare,
    fetch_stock_daily_from_tushare,
)
from app.collectors.akshare_collector import (
    fetch_stock_basic_from_akshare,
    fetch_stock_daily_from_akshare,
)
from app.collectors.wind_collector import fetch_stock_basic_from_wind
from app.collectors.ifind_collector import fetch_stock_basic_from_ifind
from app.collectors.choice_collector import fetch_stock_basic_from_choice
from app.collectors.sina_collector import fetch_stock_basic_from_sina

#除tushare和akshare外为暂时占位，如用户有能力申请API可自行加入使用。
SOURCE_PRIORITY = ["tushare", "akshare", "wind", "ifind", "choice", "sina"]

SOURCE_FUNC_MAP = {
    "tushare": fetch_stock_basic_from_tushare,
    "akshare": fetch_stock_basic_from_akshare,
    "wind": fetch_stock_basic_from_wind,
    "ifind": fetch_stock_basic_from_ifind,
    "choice": fetch_stock_basic_from_choice,
    "sina": fetch_stock_basic_from_sina,
}


def dispatch_stock_basic(symbol: str):
    errors = []
    attempted_sources = 0

    for source_name in SOURCE_PRIORITY:
        func = SOURCE_FUNC_MAP.get(source_name)
        if not func:
            continue

        attempted_sources += 1
        result = func(symbol)

        if isinstance(result, list) and result:
            return {
                "source": source_name,
                "symbol": symbol,
                "data": result,
                "fallback_used": attempted_sources > 1
            }

        if isinstance(result, dict) and result.get("error"):
            errors.append({
                "source": source_name,
                "error": result["error"]
            })

    return {
        "source": None,
        "symbol": symbol,
        "data": [],
        "fallback_used": attempted_sources > 1,
        "errors": errors
    }

DAILY_SOURCE_FUNC_MAP = {
    "tushare": fetch_stock_daily_from_tushare,
    "akshare": fetch_stock_daily_from_akshare,
}


def dispatch_stock_daily(symbol: str, start_date: str = None, end_date: str = None):
    errors = []
    attempted_sources = 0

    for source_name in SOURCE_PRIORITY:
        func = DAILY_SOURCE_FUNC_MAP.get(source_name)
        if not func:
            continue

        attempted_sources += 1
        result = func(symbol, start_date=start_date, end_date=end_date)

        if isinstance(result, list) and result:
            return {
                "source": source_name,
                "symbol": symbol,
                "data": result,
                "fallback_used": attempted_sources > 1
            }

        if isinstance(result, dict) and result.get("error"):
            errors.append({
                "source": source_name,
                "error": result["error"]
            })

    return {
        "source": None,
        "symbol": symbol,
        "data": [],
        "fallback_used": attempted_sources > 1,
        "errors": errors
    }
