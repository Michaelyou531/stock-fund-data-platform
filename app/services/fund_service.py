from app.database import SessionLocal
from app.collectors.fund_collector import (
    normalize_fund_code,
    fetch_fund_basic_from_tushare,
    fetch_fund_nav_from_tushare,
)
from app.models.fund_basic_info import FundBasicInfo
from app.models.fund_nav import FundNav


def get_fund_basic_info(fund_code: str):
    data = fetch_fund_basic_from_tushare(fund_code)
    return {
        "source": "tushare",
        "fund_code": normalize_fund_code(fund_code),
        "data": data
    }


def get_fund_nav_info(fund_code: str, start_date: str = None, end_date: str = None):
    data = fetch_fund_nav_from_tushare(
        fund_code=fund_code,
        start_date=start_date,
        end_date=end_date,
    )
    return {
        "source": "tushare",
        "fund_code": normalize_fund_code(fund_code),
        "data": data
    }


def save_fund_basic_info(fund_code: str):
    result = get_fund_basic_info(fund_code)
    data = result.get("data", [])

    if isinstance(data, dict) and data.get("error"):
        return {
            "success": False,
            "message": "基金基础信息获取失败",
            "error": data.get("error")
        }

    if not data:
        return {
            "success": False,
            "message": "未获取到基金基础信息",
            "result": result
        }

    db = SessionLocal()

    try:
        saved_count = 0

        for item in data:
            code = item.get("fund_code")
            if not code:
                continue

            existing = (
                db.query(FundBasicInfo)
                .filter(FundBasicInfo.fund_code == code)
                .first()
            )

            if existing:
                existing.name = item.get("name")
                existing.management = item.get("management")
                existing.custodian = item.get("custodian")
                existing.fund_type = item.get("fund_type")
                existing.found_date = item.get("found_date")
                existing.list_date = item.get("list_date")
                existing.issue_amount = item.get("issue_amount")
                existing.invest_type = item.get("invest_type")
                existing.status = item.get("status")
                existing.source = item.get("source")
            else:
                row = FundBasicInfo(
                    fund_code=item.get("fund_code"),
                    name=item.get("name"),
                    management=item.get("management"),
                    custodian=item.get("custodian"),
                    fund_type=item.get("fund_type"),
                    found_date=item.get("found_date"),
                    list_date=item.get("list_date"),
                    issue_amount=item.get("issue_amount"),
                    invest_type=item.get("invest_type"),
                    status=item.get("status"),
                    source=item.get("source"),
                )
                db.add(row)

            saved_count += 1

        db.commit()

        return {
            "success": True,
            "message": "基金基础信息保存成功",
            "count": saved_count,
            "source": "tushare",
        }

    except Exception as e:
        db.rollback()
        return {
            "success": False,
            "message": f"基金基础信息保存失败：{str(e)}"
        }

    finally:
        db.close()


def save_fund_nav_info(fund_code: str, start_date: str = None, end_date: str = None):
    result = get_fund_nav_info(
        fund_code=fund_code,
        start_date=start_date,
        end_date=end_date,
    )

    data = result.get("data", [])

    if isinstance(data, dict) and data.get("error"):
        return {
            "success": False,
            "message": "基金净值获取失败",
            "error": data.get("error")
        }

    if not data:
        return {
            "success": False,
            "message": "未获取到基金净值数据",
            "result": result
        }

    db = SessionLocal()

    try:
        saved_count = 0

        for item in data:
            code = item.get("fund_code")
            nav_date = item.get("nav_date")

            if not code or not nav_date:
                continue

            existing = (
                db.query(FundNav)
                .filter(
                    FundNav.fund_code == code,
                    FundNav.nav_date == nav_date
                )
                .first()
            )

            if existing:
                existing.ann_date = item.get("ann_date")
                existing.unit_nav = item.get("unit_nav")
                existing.accum_nav = item.get("accum_nav")
                existing.accum_div = item.get("accum_div")
                existing.net_asset = item.get("net_asset")
                existing.total_netasset = item.get("total_netasset")
                existing.adj_nav = item.get("adj_nav")
                existing.source = item.get("source")
            else:
                row = FundNav(
                    fund_code=item.get("fund_code"),
                    ann_date=item.get("ann_date"),
                    nav_date=item.get("nav_date"),
                    unit_nav=item.get("unit_nav"),
                    accum_nav=item.get("accum_nav"),
                    accum_div=item.get("accum_div"),
                    net_asset=item.get("net_asset"),
                    total_netasset=item.get("total_netasset"),
                    adj_nav=item.get("adj_nav"),
                    source=item.get("source"),
                )
                db.add(row)

            saved_count += 1

        db.commit()

        return {
            "success": True,
            "message": "基金净值保存成功",
            "count": saved_count,
            "source": "tushare",
        }

    except Exception as e:
        db.rollback()
        return {
            "success": False,
            "message": f"基金净值保存失败：{str(e)}"
        }

    finally:
        db.close()


def get_fund_basic_info_from_db(fund_code: str):
    db = SessionLocal()

    try:
        code = normalize_fund_code(fund_code)

        row = (
            db.query(FundBasicInfo)
            .filter(FundBasicInfo.fund_code == code)
            .first()
        )

        if not row:
            return {
                "success": False,
                "message": "本地数据库中未找到该基金基础信息"
            }

        return {
            "success": True,
            "data": {
                "fund_code": row.fund_code,
                "name": row.name,
                "management": row.management,
                "custodian": row.custodian,
                "fund_type": row.fund_type,
                "found_date": row.found_date,
                "list_date": row.list_date,
                "issue_amount": row.issue_amount,
                "invest_type": row.invest_type,
                "status": row.status,
                "source": row.source,
            }
        }

    finally:
        db.close()


def get_fund_nav_info_from_db(fund_code: str, start_date: str = None, end_date: str = None):
    db = SessionLocal()

    try:
        code = normalize_fund_code(fund_code)

        query = db.query(FundNav).filter(FundNav.fund_code == code)

        if start_date:
            query = query.filter(FundNav.nav_date >= start_date)

        if end_date:
            query = query.filter(FundNav.nav_date <= end_date)

        rows = query.order_by(FundNav.nav_date.desc()).all()

        result = []

        for row in rows:
            result.append({
                "fund_code": row.fund_code,
                "ann_date": row.ann_date,
                "nav_date": row.nav_date,
                "unit_nav": row.unit_nav,
                "accum_nav": row.accum_nav,
                "accum_div": row.accum_div,
                "net_asset": row.net_asset,
                "total_netasset": row.total_netasset,
                "adj_nav": row.adj_nav,
                "source": row.source,
            })

        return {
            "success": True,
            "count": len(result),
            "data": result
        }

    finally:
        db.close()