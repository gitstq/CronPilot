"""
Tests for CronPilot - AI Engine Module
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from ai_engine import AIEngine


class TestAIEngineEveryMinutes(unittest.TestCase):
    """Test 'every X minutes' parsing."""

    def setUp(self):
        self.ai = AIEngine()

    def test_every_minute(self):
        result = self.ai.parse_natural_language("every minute")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "* * * * *")

    def test_every_5_minutes(self):
        result = self.ai.parse_natural_language("every 5 minutes")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "*/5 * * * *")

    def test_every_10_minutes(self):
        result = self.ai.parse_natural_language("every 10 minutes")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "*/10 * * * *")

    def test_every_15_minutes(self):
        result = self.ai.parse_natural_language("every 15 minutes")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "*/15 * * * *")

    def test_every_30_minutes(self):
        result = self.ai.parse_natural_language("every 30 minutes")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "*/30 * * * *")


class TestAIEngineHourly(unittest.TestCase):
    """Test hourly patterns."""

    def setUp(self):
        self.ai = AIEngine()

    def test_hourly(self):
        result = self.ai.parse_natural_language("hourly")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "0 * * * *")

    def test_every_hour(self):
        result = self.ai.parse_natural_language("every hour")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "0 * * * *")

    def test_every_2_hours(self):
        result = self.ai.parse_natural_language("every 2 hours")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "0 */2 * * *")

    def test_half_hour(self):
        result = self.ai.parse_natural_language("every half hour")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "*/30 * * * *")


class TestAIEngineDaily(unittest.TestCase):
    """Test daily patterns."""

    def setUp(self):
        self.ai = AIEngine()

    def test_daily(self):
        result = self.ai.parse_natural_language("daily")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "0 0 * * *")

    def test_every_day(self):
        result = self.ai.parse_natural_language("every day")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "0 0 * * *")

    def test_at_specific_time(self):
        result = self.ai.parse_natural_language("at 09:30")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "30 9 * * *")

    def test_at_midnight(self):
        result = self.ai.parse_natural_language("at midnight")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "0 0 * * *")

    def test_at_noon(self):
        result = self.ai.parse_natural_language("at noon")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "0 12 * * *")


class TestAIEngineWeekly(unittest.TestCase):
    """Test weekly patterns."""

    def setUp(self):
        self.ai = AIEngine()

    def test_weekly(self):
        result = self.ai.parse_natural_language("weekly")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "0 0 * * 0")

    def test_every_week_monday(self):
        result = self.ai.parse_natural_language("every week on monday")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "0 0 * * 1")

    def test_every_week_friday_at_5pm(self):
        result = self.ai.parse_natural_language("every week on friday at 17:00")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "0 17 * * 5")


class TestAIEngineMonthly(unittest.TestCase):
    """Test monthly patterns."""

    def setUp(self):
        self.ai = AIEngine()

    def test_monthly(self):
        result = self.ai.parse_natural_language("monthly")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "0 0 1 * *")

    def test_every_month_15th(self):
        result = self.ai.parse_natural_language("every month on the 15th day")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "0 0 15 * *")


class TestAIEngineComplex(unittest.TestCase):
    """Test complex natural language patterns."""

    def setUp(self):
        self.ai = AIEngine()

    def test_weekdays_at_9am(self):
        result = self.ai.parse_natural_language("at 09:00 on weekdays")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "0 9 * * 1-5")

    def test_backup_every_day_at_midnight(self):
        result = self.ai.parse_natural_language("run backup every day at midnight")
        self.assertIsNotNone(result)
        self.assertIn("explanation", result)

    def test_cleanup_every_sunday(self):
        result = self.ai.parse_natural_language("cleanup every sunday at 3am")
        self.assertIsNotNone(result)

    def test_report_every_weekday_at_5pm(self):
        result = self.ai.parse_natural_language("send report every weekday at 17:00")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "0 17 * * 1-5")


class TestAIEngineEdgeCases(unittest.TestCase):
    """Test edge cases."""

    def setUp(self):
        self.ai = AIEngine()

    def test_gibberish(self):
        result = self.ai.parse_natural_language("xyzzy foobar")
        self.assertIsNone(result)

    def test_empty(self):
        result = self.ai.parse_natural_language("")
        self.assertIsNone(result)

    def test_yearly(self):
        result = self.ai.parse_natural_language("yearly")
        self.assertIsNotNone(result)
        self.assertEqual(result["expression"], "0 0 1 1 *")


if __name__ == "__main__":
    unittest.main()
