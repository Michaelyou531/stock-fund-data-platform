from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from scripts.batch_fetch_daily import run_batch_fetch

class BatchFetchRequest(BaseModel):
    max_stock_count: int = 100
    days: int = 30
    sleep_seconds: float = 0.5
    industry: Optional[str] = None

router = APIRouter()

@router.get("/ping")
def ping():
    return {"status": "ok", "message": "task router is ready"}

@router.post("/batch-fetch")
def batch_fetch(req: BatchFetchRequest):

    if req.max_stock_count > 500:
        return {
            "success": False,
            "message": "股票数量不能超过500"
        }

    if req.days > 365:
        return {
            "success": False,
            "message": "采集天数不能超过365"
        }

    if req.sleep_seconds < 0.2:
        return {
            "success": False,
            "message": "采集间隔不能小于0.2秒"
        }

    run_batch_fetch(
        max_stock_count=req.max_stock_count,
        days=req.days,
        sleep_seconds=req.sleep_seconds,
        industry=req.industry,
    )

    return {
        "success": True,
        "message": "批量采集完成",
        "params": req.dict()
    }