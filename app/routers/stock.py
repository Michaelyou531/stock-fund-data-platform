from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.services.stock_service import (
    get_stock_basic_info,
    get_stock_daily_info,
    get_stock_realtime_info,
    get_latest_realtime,
    get_realtime_history,
    save_stock_basic_info,
    save_stock_daily_info,
    get_stock_basic_info_from_db,
    get_stock_daily_info_from_db,
    find_stock_by_keyword,
    ai_search_stock_data,
    query_realtime_and_save,
)

router = APIRouter()


class AIQueryRequest(BaseModel):
    question: str
    output_format: str = "json"


@router.get("/basic/{symbol}")
def stock_basic(symbol: str):
    return get_stock_basic_info(symbol)


@router.get("/daily/{symbol}")
def stock_daily(symbol: str, start_date: str = None, end_date: str = None):
    return get_stock_daily_info(symbol, start_date=start_date, end_date=end_date)


@router.get("/realtime")
def stock_realtime(
    ts_codes: str = Query(..., description="多个股票用逗号分隔，如 000001.SZ,600000.SH"),
    src: str = Query("sina", description="数据源：sina 或 dc"),
):
    return get_stock_realtime_info(ts_codes=ts_codes, src=src)


@router.get("/realtime/latest")
def realtime_latest(ts_code: str):
    return get_latest_realtime(ts_code)


@router.get("/realtime/query")
def realtime_query(ts_code: str, src: str = "sina"):
    return query_realtime_and_save(ts_code=ts_code, src=src)


@router.get("/realtime/history")
def realtime_history(ts_code: str, limit: int = 20):
    return get_realtime_history(ts_code, limit)


@router.get("/basic/save/{symbol}")
def stock_basic_save(symbol: str):
    return save_stock_basic_info(symbol)


@router.get("/daily/save/{symbol}")
def stock_daily_save(symbol: str, start_date: str = None, end_date: str = None):
    return save_stock_daily_info(symbol, start_date=start_date, end_date=end_date)


@router.get("/basic/db/{symbol}")
def stock_basic_db(symbol: str):
    return get_stock_basic_info_from_db(symbol)


@router.get("/daily/db/{symbol}")
def stock_daily_db(symbol: str, start_date: str = None, end_date: str = None):
    return get_stock_daily_info_from_db(symbol, start_date=start_date, end_date=end_date)


@router.get("/search")
def stock_search(keyword: str):
    return {
        "keyword": keyword,
        "data": find_stock_by_keyword(keyword)
    }


@router.post("/ai/search")
def ai_search(req: AIQueryRequest):
    return ai_search_stock_data(
        question=req.question,
        output_format=req.output_format,
    )