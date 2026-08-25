from fastapi import APIRouter

from app.services.fund_service import (
    get_fund_basic_info,
    get_fund_nav_info,
    save_fund_basic_info,
    save_fund_nav_info,
    get_fund_basic_info_from_db,
    get_fund_nav_info_from_db,
)

router = APIRouter()


@router.get("/basic/{fund_code}")
def fund_basic(fund_code: str):
    try:
        return get_fund_basic_info(fund_code)
    except Exception as e:
        return {
            "success": False,
            "message": "基金基础信息查询失败",
            "fund_code": fund_code,
            "error": str(e),
        }


@router.get("/nav/{fund_code}")
def fund_nav(fund_code: str, start_date: str = None, end_date: str = None):
    try:
        return get_fund_nav_info(
            fund_code=fund_code,
            start_date=start_date,
            end_date=end_date,
        )
    except Exception as e:
        return {
            "success": False,
            "message": "基金净值查询失败",
            "fund_code": fund_code,
            "error": str(e),
        }


@router.get("/basic/save/{fund_code}")
def fund_basic_save(fund_code: str):
    try:
        return save_fund_basic_info(fund_code)
    except Exception as e:
        return {
            "success": False,
            "message": "基金基础信息保存失败",
            "fund_code": fund_code,
            "error": str(e),
        }


@router.get("/nav/save/{fund_code}")
def fund_nav_save(fund_code: str, start_date: str = None, end_date: str = None):
    try:
        return save_fund_nav_info(
            fund_code=fund_code,
            start_date=start_date,
            end_date=end_date,
        )
    except Exception as e:
        return {
            "success": False,
            "message": "基金净值保存失败",
            "fund_code": fund_code,
            "error": str(e),
        }


@router.get("/basic/db/{fund_code}")
def fund_basic_db(fund_code: str):
    try:
        return get_fund_basic_info_from_db(fund_code)
    except Exception as e:
        return {
            "success": False,
            "message": "基金基础信息本地查询失败",
            "fund_code": fund_code,
            "error": str(e),
        }


@router.get("/nav/db/{fund_code}")
def fund_nav_db(fund_code: str, start_date: str = None, end_date: str = None):
    try:
        return get_fund_nav_info_from_db(
            fund_code=fund_code,
            start_date=start_date,
            end_date=end_date,
        )
    except Exception as e:
        return {
            "success": False,
            "message": "基金净值本地查询失败",
            "fund_code": fund_code,
            "error": str(e),
        }