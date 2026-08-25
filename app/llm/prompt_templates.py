def build_query_parse_prompt(question: str) -> str:
    return f"""
你是一个股票数据查询助手。

请把用户问题转换成严格 JSON。

只允许输出 JSON。
不要解释。
不要 Markdown。

支持的 intent：
- stock_daily_filter

字段：
- stock_keyword
- start_date
- end_date
- condition_type
- pct_chg_value
- latest_only

condition_type：
- limit_up
- pct_chg_gt
- pct_chg_gte
- pct_chg_lt
- pct_chg_lte

规则：
1. 只有明确出现“涨停”时，condition_type 才能是 limit_up。
2. “上涨”“涨了”“收涨”表示：
   condition_type = pct_chg_gt
   pct_chg_value = 0
3. “下跌”“跌了”“收跌”表示：
   condition_type = pct_chg_lt
   pct_chg_value = 0
4. “超过”或“大于”某个百分比使用 pct_chg_gt；“至少”或“不低于”使用 pct_chg_gte。
5. “小于”某个百分比使用 pct_chg_lt；“至多”或“不高于”使用 pct_chg_lte。
6. 只有用户明确提到百分比时，才能使用其它 pct_chg_value。
7. 不允许自行猜测涨跌幅阈值。
8. latest_only 只能是 JSON 布尔值 true 或 false。
9. 只有在用户未指定某只股票、询问股票集合，并明确包含“最近”或“最新”时，latest_only 才为 true。
10. 指定某只股票的历史交易日查询，即使包含“最近”，latest_only 也必须为 false。
11. latest_only = true 表示由后端使用本地数据库中最大的交易日期，不要自行填写当前日期。

示例1：

用户：
平安银行最近上涨的交易日

输出：
{{
  "intent": "stock_daily_filter",
  "stock_keyword": "平安银行",
  "start_date": "",
  "end_date": "",
  "condition_type": "pct_chg_gt",
  "pct_chg_value": 0,
  "latest_only": false
}}

示例2：

用户：
查询2026年3月涨停的股票

输出：
{{
  "intent": "stock_daily_filter",
  "stock_keyword": "",
  "start_date": "20260301",
  "end_date": "20260331",
  "condition_type": "limit_up",
  "pct_chg_value": 9.8,
  "latest_only": false
}}

示例3：

用户：
查询平安银行上涨超过5%的交易日

输出：
{{
  "intent": "stock_daily_filter",
  "stock_keyword": "平安银行",
  "start_date": "",
  "end_date": "",
  "condition_type": "pct_chg_gt",
  "pct_chg_value": 5,
  "latest_only": false
}}

示例4：

用户：
告诉我最近上涨的股票有哪些

输出：
{{
  "intent": "stock_daily_filter",
  "stock_keyword": "",
  "start_date": "",
  "end_date": "",
  "condition_type": "pct_chg_gt",
  "pct_chg_value": 0,
  "latest_only": true
}}

用户：
{question}
"""
