import json
import re
import httpx

from app.config import settings
from app.llm.prompt_templates import build_query_parse_prompt


class OllamaRequestError(RuntimeError):
    """Ollama 请求或响应格式异常。"""


def call_ollama(prompt: str) -> str:
    try:
        response = httpx.post(
            settings.OLLAMA_URL,
            json={
                "model": settings.LLM_MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=60
        )
        response.raise_for_status()
    except httpx.TimeoutException as e:
        raise OllamaRequestError("Ollama 请求超时") from e
    except httpx.HTTPStatusError as e:
        raise OllamaRequestError(
            f"Ollama HTTP 请求失败，状态码：{e.response.status_code}"
        ) from e
    except httpx.RequestError as e:
        raise OllamaRequestError("无法连接 Ollama 服务") from e

    try:
        payload = response.json()
    except json.JSONDecodeError as e:
        raise OllamaRequestError("Ollama 返回格式无效") from e

    if not isinstance(payload, dict) or not isinstance(payload.get("response", ""), str):
        raise OllamaRequestError("Ollama 返回格式无效")

    return payload.get("response", "")


def extract_json(text: str) -> dict:
    """
    防止模型输出多余文字，尽量从结果中提取 JSON。
    """
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise ValueError(f"未找到 JSON：{text}")

    return json.loads(match.group(0))


def parse_stock_query(question: str) -> dict:
    prompt = build_query_parse_prompt(question)

    try:
        raw = call_ollama(prompt)
    except OllamaRequestError as e:
        return {
            "error": "大模型请求失败",
            "detail": str(e)
        }

    try:
        return extract_json(raw)
    except ValueError as e:
        return {
            "error": "查询条件解析失败",
            "raw": raw,
            "detail": str(e)
        }


def summarize_stock_data(stock_name: str, data: list) -> str:
    if not data:
        return "暂无数据可供分析。"

    sample_data = data[:10]

    prompt = f"""
你是一个谨慎的金融数据摘要助手。

请根据给定股票数据生成简短中文摘要。

严格要求：
1. 只能使用数据中出现的字段，不得编造原因、身份、市场情绪或投资结论。
2. 不得使用“涨停”“强劲需求”“前景充满信心”等没有数据直接支持的表述。
3. 如果数据中最大 pct_chg 小于 9.8，不得提到“涨停”。
4. 控制在 80 字以内。
5. 只输出摘要正文，不要 Markdown。

股票名称：{stock_name}

数据：
{sample_data}
"""

    try:
        summary = call_ollama(prompt)
        if not summary:
            return "摘要生成失败：模型未返回内容。"
        return summary.strip()
    except OllamaRequestError as e:
        return f"摘要生成失败：{str(e)}"
