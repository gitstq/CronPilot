"""
Tests for CronPilot - Cron Parser Module
"""

import sys
import os
import unittest
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from cron_parser import CronParser


class TestCronParserValidation(unittest.TestCase):
    """Test cron expression validation."""

    def test_valid_every_minute(self):
        self.assertTrue(CronParser.validate("* * * * *"))

    def test_valid_every_five_minutes(self):
        self.assertTrue(CronParser.validate("*/5 * * * *"))

    def test_valid_specific_time(self):
        self.assertTrue(CronParser.validate("30 14 * * *"))

    def test_valid_weekday_range(self):
        self.assertTrue(CronParser.validate("0 9 * * 1-5"))

    def test_valid_month_range(self):
        self.assertTrue(CronParser.validate("0 0 1 1-6 *"))

    def test_valid_complex(self):
        self.assertTrue(CronParser.validate("*/15 9-17 * * MON-FRI"))

    def test_invalid_too_few_fields(self):
        self.assertFalse(CronParser.validate("* * *"))

    def test_invalid_too_many_fields(self):
        self.assertFalse(CronParser.validate("* * * * * *"))

    def test_invalid_minute_range(self):
        self.assertFalse(CronParser.validate("60 * * * *"))

    def test_invalid_hour_range(self):
        self.assertFalse(CronParser.validate("0 25 * * *"))

    def test_invalid_day_range(self):
        self.assertFalse(CronParser.validate("0 0 32 * *"))

    def test_empty_expression(self):
        self.assertFalse(CronParser.validate(""))


class TestCronParserMatches(unittest.TestCase):
    """Test cron expression matching."""

    def test_every_minute_matches(self):
        dt = datetime(2025, 1, 15, 10, 30)
        self.assertTrue(CronParser.matches("* * * * *", dt))

    def test_specific_minute_matches(self):
        dt = datetime(2025, 1, 15, 10, 30)
        self.assertTrue(CronParser.matches("30 * * * *", dt))

    def test_specific_minute_no_match(self):
        dt = datetime(2025, 1, 15, 10, 30)
        self.assertFalse(CronParser.matches("45 * * * *", dt))

    def test_specific_hour_matches(self):
        dt = datetime(2025, 1, 15, 14, 0)
        self.assertTrue(CronParser.matches("0 14 * * *", dt))

    def test_weekday_matches(self):
        # 2025-01-15 is a Wednesday (weekday=2)
        dt = datetime(2025, 1, 15, 9, 0)
        self.assertTrue(CronParser.matches("0 9 * * 3", dt))

    def test_weekday_no_match(self):
        dt = datetime(2025, 1, 15, 9, 0)  # Wednesday
        self.assertFalse(CronParser.matches("0 9 * * 1", dt))  # Monday

    def test_range_matches(self):
        dt = datetime(2025, 1, 15, 10, 0)
        self.assertTrue(CronParser.matches("0 9-17 * * *", dt))

    def test_range_no_match(self):
        dt = datetime(2025, 1, 15, 8, 0)
        self.assertFalse(CronParser.matches("0 9-17 * * *", dt))

    def test_step_matches(self):
        dt = datetime(2025, 1, 15, 10, 15)
        self.assertTrue(CronParser.matches("*/15 * * * *", dt))

    def test_step_no_match(self):
        dt = datetime(2025, 1, 15, 10, 7)
        self.assertFalse(CronParser.matches("*/15 * * * *", dt))


class TestCronParserNextRun(unittest.TestCase):
    """Test next run time calculation."""

    def test_every_minute(self):
        base = datetime(2025, 1, 15, 10, 0)
        results = CronParser.get_next_run("* * * * *", n=3, base_time=base)
        self.assertEqual(len(results), 3)
        self.assertEqual(results[0], datetime(2025, 1, 15, 10, 1))
        self.assertEqual(results[1], datetime(2025, 1, 15, 10, 2))
        self.assertEqual(results[2], datetime(2025, 1, 15, 10, 3))

    def test_hourly(self):
        base = datetime(2025, 1, 15, 10, 30)
        results = CronParser.get_next_run("0 * * * *", n=2, base_time=base)
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0], datetime(2025, 1, 15, 11, 0))
        self.assertEqual(results[1], datetime(2025, 1, 15, 12, 0))

    def test_daily_midnight(self):
        base = datetime(2025, 1, 15, 10, 0)
        results = CronParser.get_next_run("0 0 * * *", n=1, base_time=base)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0], datetime(2025, 1, 16, 0, 0))


class TestCronParserExplain(unittest.TestCase):
    """Test cron expression explanation."""

    def test_explain_every_minute(self):
        result = CronParser.explain("* * * * *")
        self.assertIsNotNone(result)
        self.assertIn("minute", result.lower())

    def test_explain_specific_time(self):
        result = CronParser.explain("30 9 * * *")
        self.assertIsNotNone(result)

    def test_explain_weekdays(self):
        result = CronParser.explain("0 9 * * 1-5")
        self.assertIsNotNone(result)

    def test_explain_invalid(self):
        result = CronParser.explain("invalid")
        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
