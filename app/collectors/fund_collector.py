from app.collectors.tushare_collector import get_tushare_pro


def normalize_fund_code(fund_code: str):
    fund_code = fund_code.strip()
    if "." in fund_code:
        return fund_code
    return f"{fund_code}.OF"


def fetch_fund_basic_from_tushare(fund_code: str):
    try:
        pro = get_tushare_pro()
        target_code = normalize_fund_code(fund_code)

        result = []

        for market in ["O", "E"]:
            df = pro.fund_basic(
                market=market,
                fields="ts_code,name,management,custodian,fund_type,found_date,list_date,issue_amount,invest_type,status"
            )

            if df is None or df.empty:
                continue

            matched = df[df["ts_code"] == target_code]

            if matched.empty:
                continue

            for _, row in matched.iterrows():
                result.append({
                    "fund_code": row.get("ts_code"),
                    "name": row.get("name"),
                    "management": row.get("management"),
                    "custodian": row.get("custodian"),
                    "fund_type": row.get("fund_type"),
                    "found_date": str(row.get("found_date")) if row.get("found_date") is not None else None,
                    "list_date": str(row.get("list_date")) if row.get("list_date") is not None else None,
                    "issue_amount": row.get("issue_amount"),
                    "invest_type": row.get("invest_type"),
                    "status": row.get("status"),
                    "source": "tushare",
                })

            if result:
                break

        return result

    except Exception as e:
        return {"error": str(e)}


def fetch_fund_nav_from_tushare(fund_code: str, start_date: str = None, end_date: str = None):
    try:
        pro = get_tushare_pro()
        target_code = normalize_fund_code(fund_code)

        df = pro.fund_nav(
            ts_code=target_code,
            start_date=start_date,
            end_date=end_date,
            fields="ts_code,ann_date,nav_date,unit_nav,accum_nav,accum_div,net_asset,total_netasset,adj_nav"
        )

        if df is None or df.empty:
            return []

        result = []

        for _, row in df.iterrows():
            result.append({
                "fund_code": row.get("ts_code"),
                "ann_date": str(row.get("ann_date")) if row.get("ann_date") is not None else None,
                "nav_date": str(row.get("nav_date")) if row.get("nav_date") is not None else None,
                "unit_nav": row.get("unit_nav"),
                "accum_nav": row.get("accum_nav"),
                "accum_div": row.get("accum_div"),
                "net_asset": row.get("net_asset"),
                "total_netasset": row.get("total_netasset"),
                "adj_nav": row.get("adj_nav"),
                "source": "tushare",
            })

        return result

    except Exception as e:
        return {"error": str(e)}
