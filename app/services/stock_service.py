import math

from sqlalchemy import func

from app.collectors.source_dispatcher import dispatch_stock_basic, dispatch_stock_daily
from app.collectors.tushare_collector import fetch_realtime_quote_from_tushare
from app.database import SessionLocal
from app.models.stock_realtime_snapshot import StockRealtimeSnapshot
from app.models.stock_basic_info import StockBasicInfo
from app.models.stock_daily_kline import StockDailyKline
from app.llm.llm_service import (
    parse_stock_query,
    summarize_stock_data,
)


def get_stock_basic_info(symbol: str):
    return dispatch_stock_basic(symbol)


def get_stock_daily_info(symbol: str, start_date: str = None, end_date: str = None):
    return dispatch_stock_daily(symbol, start_date=start_date, end_date=end_date)


def get_stock_realtime_info(ts_codes: str, src: str = "sina"):
    data = fetch_realtime_quote_from_tushare(ts_codes=ts_codes, src=src)
    return {
        "source": f"tushare_realtime_{src}",
        "ts_codes": ts_codes,
        "data": data
    }


def get_latest_realtime(ts_code: str):
    db = SessionLocal()
    try:
        row = (
            db.query(StockRealtimeSnapshot)
            .filter(StockRealtimeSnapshot.ts_code == ts_code)
            .order_by(StockRealtimeSnapshot.id.desc())
            .first()
        )

        if not row:
            return {"message": "暂无数据"}

        return {
            "ts_code": row.ts_code,
            "name": row.name,
            "price": row.price,
            "time": row.trade_time,
            "volume": row.volume,
            "amount": row.amount,
        }
    finally:
        db.close()


def get_realtime_history(ts_code: str, limit: int = 20):
    db = SessionLocal()
    try:
        rows = (
            db.query(StockRealtimeSnapshot)
            .filter(StockRealtimeSnapshot.ts_code == ts_code)
            .order_by(StockRealtimeSnapshot.id.desc())
            .limit(limit)
            .all()
        )

        result = []
        for row in rows:
            result.append({
                "ts_code": row.ts_code,
                "name": row.name,
                "price": row.price,
                "time": row.trade_time,
                "volume": row.volume,
                "amount": row.amount,
            })

        return list(reversed(result))
    finally:
        db.close()

def save_stock_basic_info(symbol: str):
    result = dispatch_stock_basic(symbol)
    data = result.get("data", [])

    if not data:
        return {
            "success": False,
            "message": "未获取到股票基础信息",
            "result": result
        }

    db = SessionLocal()
    try:
        saved_count = 0

        for item in data:
            ts_code = item.get("ts_code")
            if not ts_code:
                continue

            existing = (
                db.query(StockBasicInfo)
                .filter(StockBasicInfo.ts_code == ts_code)
                .first()
            )

            if existing:
                existing.symbol = item.get("symbol")
                existing.name = item.get("name")
                existing.area = item.get("area")
                existing.industry = item.get("industry")
                existing.market = item.get("market")
                existing.list_date = item.get("list_date")
                existing.source = item.get("source")
            else:
                row = StockBasicInfo(
                    ts_code=item.get("ts_code"),
                    symbol=item.get("symbol"),
                    name=item.get("name"),
                    area=item.get("area"),
                    industry=item.get("industry"),
                    market=item.get("market"),
                    list_date=item.get("list_date"),
                    source=item.get("source"),
                )
                db.add(row)

            saved_count += 1

        db.commit()

        return {
            "success": True,
            "message": "股票基础信息保存成功",
            "count": saved_count,
            "source": result.get("source"),
            "fallback_used": result.get("fallback_used", False),
        }

    except Exception as e:
        db.rollback()
        return {
            "success": False,
            "message": f"股票基础信息保存失败: {str(e)}"
        }
    finally:
        db.close()


def save_stock_daily_info(symbol: str, start_date: str = None, end_date: str = None):
    result = dispatch_stock_daily(symbol, start_date=start_date, end_date=end_date)
    data = result.get("data", [])

    if not data:
        return {
            "success": False,
            "message": "未获取到股票日线数据",
            "result": result
        }

    db = SessionLocal()
    try:
        saved_count = 0

        for item in data:
            ts_code = item.get("ts_code")
            trade_date = item.get("trade_date")

            if not ts_code or not trade_date:
                continue

            existing = (
                db.query(StockDailyKline)
                .filter(
                    StockDailyKline.ts_code == ts_code,
                    StockDailyKline.trade_date == trade_date
                )
                .first()
            )

            if existing:
                existing.symbol = item.get("symbol")
                existing.open = item.get("open")
                existing.high = item.get("high")
                existing.low = item.get("low")
                existing.close = item.get("close")
                existing.pre_close = item.get("pre_close")
                existing.change = item.get("change")
                existing.pct_chg = item.get("pct_chg")
                existing.vol = item.get("vol")
                existing.amount = item.get("amount")
                existing.source = item.get("source")
            else:
                row = StockDailyKline(
                    ts_code=item.get("ts_code"),
                    symbol=item.get("symbol"),
                    trade_date=item.get("trade_date"),
                    open=item.get("open"),
                    high=item.get("high"),
                    low=item.get("low"),
                    close=item.get("close"),
                    pre_close=item.get("pre_close"),
                    change=item.get("change"),
                    pct_chg=item.get("pct_chg"),
                    vol=item.get("vol"),
                    amount=item.get("amount"),
                    source=item.get("source"),
                )
                db.add(row)

            saved_count += 1

        db.commit()

        return {
            "success": True,
            "message": "股票日线数据保存成功",
            "count": saved_count,
            "source": result.get("source"),
            "fallback_used": result.get("fallback_used", False),
        }

    except Exception as e:
        db.rollback()
        return {
            "success": False,
            "message": f"股票日线数据保存失败: {str(e)}"
        }
    finally:
        db.close()

def get_stock_basic_info_from_db(symbol: str):
    db = SessionLocal()
    try:
        row = (
            db.query(StockBasicInfo)
            .filter(StockBasicInfo.symbol == symbol)
            .first()
        )

        if not row:
            return {
                "success": False,
                "message": "本地数据库中未找到该股票基础信息"
            }

        return {
            "success": True,
            "data": {
                "ts_code": row.ts_code,
                "symbol": row.symbol,
                "name": row.name,
                "area": row.area,
                "industry": row.industry,
                "market": row.market,
                "list_date": row.list_date,
                "source": row.source,
            }
        }

    finally:
        db.close()

def get_stock_daily_info_from_db(symbol: str, start_date: str = None, end_date: str = None):
    db = SessionLocal()
    try:
        query = db.query(StockDailyKline).filter(StockDailyKline.symbol == symbol)

        if start_date:
            query = query.filter(StockDailyKline.trade_date >= start_date)

        if end_date:
            query = query.filter(StockDailyKline.trade_date <= end_date)

        rows = query.order_by(StockDailyKline.trade_date.desc()).all()

        result = []
        for row in rows:
            result.append({
                "ts_code": row.ts_code,
                "symbol": row.symbol,
                "trade_date": row.trade_date,
                "open": row.open,
                "high": row.high,
                "low": row.low,
                "close": row.close,
                "pre_close": row.pre_close,
                "change": row.change,
                "pct_chg": row.pct_chg,
                "vol": row.vol,
                "amount": row.amount,
                "source": row.source,
            })

        return {
            "success": True,
            "count": len(result),
            "data": result
        }

    finally:
        db.close()

def _apply_pct_chg_condition(query, condition_type, threshold):
    if condition_type == "limit_up":
        return query.filter(StockDailyKline.pct_chg >= 9.8)
    if condition_type == "pct_chg_gt":
        return query.filter(StockDailyKline.pct_chg > threshold)
    if condition_type == "pct_chg_gte":
        return query.filter(StockDailyKline.pct_chg >= threshold)
    if condition_type == "pct_chg_lt":
        return query.filter(StockDailyKline.pct_chg < threshold)
    if condition_type == "pct_chg_lte":
        return query.filter(StockDailyKline.pct_chg <= threshold)
    return query


def _build_latest_market_text(effective_trade_date, total_count, data, condition_type, threshold):
    if not effective_trade_date:
        return "本地数据库暂无股票日线数据。"

    is_rising_query = condition_type == "pct_chg_gt" and threshold == 0
    result_label = "上涨股票" if is_rising_query else "符合条件的股票"

    if not data:
        return f"本地数据库最新交易日为 {effective_trade_date}，未找到{result_label}。"

    items = []
    for item in data:
        pct_chg = item.get("pct_chg")
        pct_text = f"{pct_chg:.2f}%" if pct_chg is not None else "涨跌幅未知"
        if item.get("name"):
            items.append(f"{item['name']}（{item['ts_code']}，{pct_text}）")
        else:
            items.append(f"{item['ts_code']}（{pct_text}）")

    result_intro = "涨幅居前的股票包括" if is_rising_query else "结果包括"

    return (
        f"本地数据库最新交易日为 {effective_trade_date}，共找到 {total_count} 只{result_label}。"
        f"{result_intro}：{'；'.join(items)}。"
    )


def _is_latest_market_collection_question(question: str, condition_type: str) -> bool:
    normalized_question = (question or "").replace(" ", "")
    has_latest_word = "最近" in normalized_question or "最新" in normalized_question
    asks_for_stocks = "股票" in normalized_question and (
        "哪些" in normalized_question or "列表" in normalized_question
    )
    has_movement_word = any(
        word in normalized_question
        for word in ("上涨", "涨了", "收涨", "下跌", "跌了", "收跌", "涨停", "涨幅", "跌幅")
    )
    has_movement_condition = condition_type in (
        "limit_up",
        "pct_chg_gt",
        "pct_chg_gte",
        "pct_chg_lt",
        "pct_chg_lte",
    )
    return has_latest_word and asks_for_stocks and has_movement_word and has_movement_condition


def ai_search_stock_data(question: str, output_format: str = "json"):
    parsed = parse_stock_query(question)

    if parsed.get("error"):
        return parsed

    intent = parsed.get("intent")

    if intent != "stock_daily_filter":
        return {
            "error": "暂不支持该查询类型",
            "parsed": parsed
        }

    stock_keyword = parsed.get("stock_keyword", "")
    start_date = parsed.get("start_date")
    end_date = parsed.get("end_date")
    condition_type = parsed.get("condition_type")
    pct_chg_value = parsed.get("pct_chg_value")
    latest_only = parsed.get("latest_only", False)

    supported_condition_types = (
        None,
        "",
        "limit_up",
        "pct_chg_gt",
        "pct_chg_gte",
        "pct_chg_lt",
        "pct_chg_lte",
    )
    if condition_type not in supported_condition_types:
        return {
            "error": "不支持的查询条件",
            "condition_type": condition_type,
            "parsed": parsed
        }

    if not isinstance(latest_only, bool):
        return {
            "error": "查询条件解析失败",
            "detail": "latest_only 必须是布尔值",
            "parsed": parsed
        }

    # Keep the effective intent stable when a local model mishandles this boolean.
    latest_only = not stock_keyword and _is_latest_market_collection_question(
        question,
        condition_type,
    )
    parsed = {**parsed, "latest_only": latest_only}

    pct_chg_threshold = None
    if condition_type in ("pct_chg_gt", "pct_chg_gte", "pct_chg_lt", "pct_chg_lte"):
        try:
            if isinstance(pct_chg_value, bool) or pct_chg_value is None:
                raise ValueError
            pct_chg_threshold = float(str(pct_chg_value).strip())
            if not math.isfinite(pct_chg_threshold):
                raise ValueError
        except (TypeError, ValueError):
            return {
                "error": "查询条件解析失败",
                "detail": "pct_chg_value 必须是有效数字",
                "parsed": parsed
            }

    matched_stocks = []

    if stock_keyword:
        matched_stocks = find_stock_by_keyword(stock_keyword)
        if not matched_stocks:
            return {
                "success": False,
                "message": "未在本地数据库中找到该股票，请先保存股票基础信息",
                "parsed_query": parsed
            }

    db = SessionLocal()
    try:
        latest_market_scan = latest_only and not stock_keyword

        if latest_market_scan:
            effective_trade_date = db.query(func.max(StockDailyKline.trade_date)).scalar()

            if effective_trade_date:
                latest_row_ids = (
                    db.query(func.max(StockDailyKline.id).label("id"))
                    .filter(StockDailyKline.trade_date == effective_trade_date)
                    .group_by(StockDailyKline.ts_code)
                    .subquery()
                )

                query = (
                    db.query(StockDailyKline, StockBasicInfo.name)
                    .join(latest_row_ids, StockDailyKline.id == latest_row_ids.c.id)
                    .outerjoin(StockBasicInfo, StockDailyKline.ts_code == StockBasicInfo.ts_code)
                )
                query = _apply_pct_chg_condition(
                    query,
                    condition_type,
                    pct_chg_threshold,
                )

                total_count = query.count()
                rows = (
                    query
                    .order_by(StockDailyKline.pct_chg.desc(), StockDailyKline.ts_code.asc())
                    .limit(20)
                    .all()
                )
            else:
                total_count = 0
                rows = []

            result = []
            for row, stock_name in rows:
                result.append({
                    "ts_code": row.ts_code,
                    "symbol": row.symbol,
                    "name": stock_name,
                    "trade_date": row.trade_date,
                    "close": row.close,
                    "pct_chg": row.pct_chg,
                })

            summary = _build_latest_market_text(
                effective_trade_date,
                total_count,
                result,
                condition_type,
                pct_chg_threshold,
            )
            response = {
                "success": True,
                "query": question,
                "intent": intent,
                "parsed_query": parsed,
                "matched_stocks": [],
                "effective_trade_date": effective_trade_date,
                "total_count": total_count,
                "count": len(result),
                "data": result,
                "results": result,
                "summary": summary,
            }

            if output_format == "text":
                return {
                    "success": True,
                    "format": "text",
                    "content": summary,
                    "query": question,
                    "intent": intent,
                    "effective_trade_date": effective_trade_date,
                    "total_count": total_count,
                    "count": len(result),
                    "data": result,
                    "results": result,
                }

            return response

        query = db.query(StockDailyKline)

        if matched_stocks:
            symbols = [item["symbol"] for item in matched_stocks]
            query = query.filter(StockDailyKline.symbol.in_(symbols))

        if start_date:
            query = query.filter(StockDailyKline.trade_date >= start_date)

        if end_date:
            query = query.filter(StockDailyKline.trade_date <= end_date)

        query = _apply_pct_chg_condition(query, condition_type, pct_chg_threshold)

        rows = query.order_by(StockDailyKline.trade_date.desc()).all()

        result = []
        for row in rows:
            result.append({
                "ts_code": row.ts_code,
                "symbol": row.symbol,
                "trade_date": row.trade_date,
                "open": row.open,
                "high": row.high,
                "low": row.low,
                "close": row.close,
                "pct_chg": row.pct_chg,
                "vol": row.vol,
                "amount": row.amount,
                "source": row.source,
            })

        summary = ""

        if matched_stocks:
            stock_name = matched_stocks[0]["name"]
            summary = summarize_stock_data(stock_name, result)

        response = {
            "success": True,
            "parsed_query": parsed,
            "matched_stocks": matched_stocks,
            "count": len(result),
            "data": result,
            "summary": summary,
        }
        
        if output_format == "text":
            return {
                "success": True,
                "format": "text",
                "content": summary,
            }

        return response

    finally:
        db.close()

def find_stock_by_keyword(keyword: str):
    db = SessionLocal()
    try:
        rows = (
            db.query(StockBasicInfo)
            .filter(
                (StockBasicInfo.name.like(f"%{keyword}%")) |
                (StockBasicInfo.symbol.like(f"%{keyword}%")) |
                (StockBasicInfo.ts_code.like(f"%{keyword}%"))
            )
            .limit(10)
            .all()
        )

        result = []
        for row in rows:
            result.append({
                "ts_code": row.ts_code,
                "symbol": row.symbol,
                "name": row.name,
                "industry": row.industry,
                "market": row.market,
                "source": row.source,
            })

        return result
    finally:
        db.close()

def query_realtime_and_save(ts_code: str, src: str = "sina"):
    """
    用户临时查询某只股票实时行情：
    1. 调用 Tushare realtime_quote
    2. 保存到 stock_realtime_snapshot
    3. 返回最新快照
    """
    data = fetch_realtime_quote_from_tushare(ts_codes=ts_code, src=src)

    if isinstance(data, dict) and data.get("error"):
        return {
            "success": False,
            "message": "实时行情获取失败",
            "error": data.get("error")
        }

    if not isinstance(data, list) or not data:
        return {
            "success": False,
            "message": "未获取到实时行情数据"
        }

    item = data[0]

    if not item.get("ts_code"):
        return {
            "success": False,
            "message": "实时行情数据缺少股票代码",
            "raw": item
        }

    db = SessionLocal()

    try:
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
        db.refresh(row)

        return {
            "success": True,
            "message": "实时行情查询成功",
            "data": {
                "ts_code": row.ts_code,
                "name": row.name,
                "price": row.price,
                "time": row.trade_time,
                "trade_date": row.trade_date,
                "volume": row.volume,
                "amount": row.amount,
            }
        }

    except Exception as e:
        db.rollback()
        return {
            "success": False,
            "message": f"实时行情保存失败：{str(e)}"
        }

    finally:
        db.close()
