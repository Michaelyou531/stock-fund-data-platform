import unittest

from app.collectors.normalizers import (
    normalize_stock_daily_from_akshare,
    normalize_stock_daily_from_tushare,
)


class StockDailyNormalizerTests(unittest.TestCase):
    def test_tushare_daily_units_are_already_in_common_schema(self):
        normalized = normalize_stock_daily_from_tushare(
            {
                "ts_code": "000001.SZ",
                "trade_date": "20260821",
                "vol": 1234.5,
                "amount": 1000.0,
            }
        )

        self.assertEqual(normalized["vol"], 1234.5)
        self.assertEqual(normalized["amount"], 1000.0)

    def test_akshare_daily_amount_is_converted_from_yuan_to_thousands(self):
        normalized = normalize_stock_daily_from_akshare(
            "000001",
            {
                "日期": "2026-08-21",
                "成交量": 1234.5,
                "成交额": 1000000.0,
            },
        )

        self.assertEqual(normalized["vol"], 1234.5)
        self.assertEqual(normalized["amount"], 1000.0)

    def test_akshare_daily_missing_amount_remains_none(self):
        normalized = normalize_stock_daily_from_akshare(
            "000001",
            {
                "日期": "2026-08-21",
                "成交量": None,
                "成交额": None,
            },
        )

        self.assertIsNone(normalized["vol"])
        self.assertIsNone(normalized["amount"])


if __name__ == "__main__":
    unittest.main()
