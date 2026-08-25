import json
import unittest
from unittest.mock import patch

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.llm import llm_service
from app.models.stock_basic_info import StockBasicInfo
from app.models.stock_daily_kline import StockDailyKline
from app.services import stock_service


class AIQuerySemanticsTest(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(self.engine)
        self.session_factory = sessionmaker(bind=self.engine)

    def tearDown(self):
        Base.metadata.drop_all(self.engine)
        self.engine.dispose()

    def add_basic(self, ts_code, symbol, name):
        with self.session_factory() as db:
            db.add(StockBasicInfo(ts_code=ts_code, symbol=symbol, name=name))
            db.commit()

    def add_daily(self, ts_code, symbol, trade_date, pct_chg, close=10.0):
        with self.session_factory() as db:
            db.add(
                StockDailyKline(
                    ts_code=ts_code,
                    symbol=symbol,
                    trade_date=trade_date,
                    close=close,
                    pct_chg=pct_chg,
                    source="test",
                )
            )
            db.commit()

    def run_query(
        self,
        parsed,
        output_format="json",
        question="告诉我最近上涨的股票有哪些",
    ):
        with (
            patch.object(stock_service, "SessionLocal", self.session_factory),
            patch.object(
                llm_service,
                "call_ollama",
                return_value=json.dumps(parsed, ensure_ascii=False),
            ),
            patch.object(stock_service, "summarize_stock_data", return_value="历史数据摘要"),
        ):
            return stock_service.ai_search_stock_data(
                question,
                output_format=output_format,
            )

    @staticmethod
    def latest_rising_intent():
        return {
            "intent": "stock_daily_filter",
            "stock_keyword": "",
            "start_date": "",
            "end_date": "",
            "condition_type": "pct_chg_gt",
            "pct_chg_value": 0,
            "latest_only": True,
        }

    def test_case_1_pct_chg_gt_excludes_zero(self):
        self.add_daily("000001.SZ", "000001", "20260821", 1.0)
        self.add_daily("000002.SZ", "000002", "20260821", 0.0)

        response = self.run_query(self.latest_rising_intent())

        self.assertEqual([item["ts_code"] for item in response["data"]], ["000001.SZ"])

    def test_case_2_latest_market_query_uses_database_max_date(self):
        self.add_daily("000001.SZ", "000001", "20260820", 5.0)
        self.add_daily("000002.SZ", "000002", "20260821", 1.0)

        response = self.run_query(self.latest_rising_intent())

        self.assertEqual(response["effective_trade_date"], "20260821")
        self.assertEqual({item["trade_date"] for item in response["data"]}, {"20260821"})

    def test_case_3_only_rising_stocks_are_sorted_descending(self):
        rows = [
            ("000001.SZ", "000001", 3.0),
            ("000002.SZ", "000002", 1.0),
            ("000003.SZ", "000003", 0.0),
            ("000004.SZ", "000004", -2.0),
        ]
        for ts_code, symbol, pct_chg in rows:
            self.add_daily(ts_code, symbol, "20260821", pct_chg)

        response = self.run_query(self.latest_rising_intent())

        self.assertEqual(
            [(item["ts_code"], item["pct_chg"]) for item in response["data"]],
            [("000001.SZ", 3.0), ("000002.SZ", 1.0)],
        )

    def test_case_4_latest_market_query_returns_at_most_twenty(self):
        for index in range(25):
            symbol = f"{index + 1:06d}"
            self.add_daily(f"{symbol}.SZ", symbol, "20260821", float(index + 1))

        response = self.run_query(self.latest_rising_intent())

        self.assertEqual(response["total_count"], 25)
        self.assertEqual(response["count"], 20)
        self.assertEqual(len(response["data"]), 20)

    def test_case_5_latest_market_result_includes_basic_name(self):
        self.add_basic("000001.SZ", "000001", "平安银行")
        self.add_daily("000001.SZ", "000001", "20260821", 3.0)

        response = self.run_query(self.latest_rising_intent())

        self.assertEqual(response["data"][0]["name"], "平安银行")

    def test_case_6_text_output_is_deterministic_and_non_empty(self):
        self.add_basic("000001.SZ", "000001", "平安银行")
        self.add_daily("000001.SZ", "000001", "20260821", 3.0)

        response = self.run_query(self.latest_rising_intent(), output_format="text")

        self.assertTrue(response["content"])
        self.assertIn("本地数据库最新交易日为 20260821", response["content"])
        self.assertIn("平安银行", response["content"])

    def test_case_7_stock_specific_query_remains_historical(self):
        self.add_basic("000001.SZ", "000001", "平安银行")
        self.add_daily("000001.SZ", "000001", "20260820", 1.0)
        self.add_daily("000001.SZ", "000001", "20260821", 2.0)
        self.add_daily("000002.SZ", "000002", "20260822", 3.0)
        parsed = {
            "intent": "stock_daily_filter",
            "stock_keyword": "平安银行",
            "start_date": "",
            "end_date": "",
            "condition_type": "pct_chg_gt",
            "pct_chg_value": 0,
        }

        response = self.run_query(parsed, question="平安银行最近上涨的交易日")

        self.assertEqual(response["count"], 2)
        self.assertEqual(
            {item["trade_date"] for item in response["data"]},
            {"20260820", "20260821"},
        )

        response_with_unexpected_latest_flag = self.run_query(
            {**parsed, "latest_only": True},
            question="平安银行最近上涨的交易日",
        )
        self.assertEqual(response_with_unexpected_latest_flag["count"], 2)
        self.assertFalse(response_with_unexpected_latest_flag["parsed_query"]["latest_only"])

    def test_market_question_recovers_when_model_clears_latest_flag(self):
        self.add_daily("000001.SZ", "000001", "20260820", 5.0)
        self.add_daily("000002.SZ", "000002", "20260821", 1.0)
        parsed = {**self.latest_rising_intent(), "latest_only": False}

        response = self.run_query(
            parsed,
            question="告诉我最近上涨的股票有哪些",
        )

        self.assertTrue(response["parsed_query"]["latest_only"])
        self.assertEqual(response["effective_trade_date"], "20260821")
        self.assertEqual([item["ts_code"] for item in response["data"]], ["000002.SZ"])

    def test_non_movement_stock_list_does_not_trigger_latest_scan(self):
        self.add_daily("000001.SZ", "000001", "20260820", 1.0)
        self.add_daily("000002.SZ", "000002", "20260821", 2.0)
        parsed = {
            "intent": "stock_daily_filter",
            "stock_keyword": "",
            "start_date": "",
            "end_date": "",
            "condition_type": None,
            "pct_chg_value": None,
            "latest_only": True,
        }

        response = self.run_query(
            parsed,
            question="最近上市的股票有哪些",
        )

        self.assertFalse(response["parsed_query"]["latest_only"])
        self.assertNotIn("effective_trade_date", response)
        self.assertEqual(response["count"], 2)

    def test_latest_market_query_returns_one_row_per_stock(self):
        self.add_daily("000001.SZ", "000001", "20260821", 3.0)
        self.add_daily("000001.SZ", "000001", "20260821", 4.0)
        self.add_daily("000002.SZ", "000002", "20260821", 1.0)

        response = self.run_query(self.latest_rising_intent())

        self.assertEqual(
            [item["ts_code"] for item in response["data"]],
            ["000001.SZ", "000002.SZ"],
        )
        self.assertEqual(response["data"][0]["pct_chg"], 4.0)


if __name__ == "__main__":
    unittest.main()
