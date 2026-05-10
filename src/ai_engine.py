"""
AI engine for natural language to cron expression conversion.
Uses rule-based parsing with pattern matching - no external AI API required.
"""

import re
from datetime import datetime


class AIEngine:
    """
    Converts natural language descriptions into cron expressions
    using intelligent pattern matching and rule-based parsing.
    Zero external dependencies - works completely offline.
    """

    # Common time patterns
    TIME_PATTERNS = {
        "midnight": (0, 0),
        "noon": (12, 0),
        "every minute": ("*", "*"),
        "hourly": (0, "*"),
        "daily": (0, 0),
        "weekly": (0, 0),
        "monthly": (0, 0),
        "yearly": (0, 0),
        "annually": (0, 0),
    }

    # Number word mappings
    NUMBER_WORDS = {
        "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
        "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
        "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
        "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
        "nineteen": 19, "twenty": 20, "twenty-one": 21, "twenty-two": 22,
        "twenty-three": 23, "twenty-four": 24, "twenty-five": 25,
        "twenty-six": 26, "twenty-seven": 27, "twenty-eight": 28,
        "twenty-nine": 29, "thirty": 30, "forty-five": 45,
        "half": 30, "quarter": 15,
    }

    WEEKDAY_MAP = {
        "monday": 1, "tuesday": 2, "wednesday": 3, "thursday": 4,
        "friday": 5, "saturday": 6, "sunday": 0,
        "mon": 1, "tue": 2, "wed": 3, "thu": 4, "fri": 5, "sat": 6, "sun": 0,
    }

    MONTH_MAP = {
        "january": 1, "february": 2, "march": 3, "april": 4,
        "may": 5, "june": 6, "july": 7, "august": 8,
        "september": 9, "october": 10, "november": 11, "december": 12,
        "jan": 1, "feb": 2, "mar": 3, "apr": 4,
        "jun": 6, "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
    }

    def parse_natural_language(self, description):
        """
        Parse a natural language description and generate a cron expression.

        Args:
            description: Natural language description of the schedule

        Returns:
            dict with keys: expression, explanation, suggested_name
            or None if parsing fails
        """
        desc = description.lower().strip()

        # Try each parsing strategy in order of specificity
        result = (
            self._parse_every_x_minutes(desc) or
            self._parse_every_x_hours(desc) or
            self._parse_monthly_pattern(desc) or
            self._parse_weekly_pattern(desc) or
            self._parse_specific_time_weekdays(desc) or
            self._parse_time_range_weekdays(desc) or
            self._parse_specific_time_daily(desc) or
            self._parse_simple_patterns(desc) or
            self._parse_time_of_day(desc)
        )

        if result:
            result["suggested_name"] = self._generate_name(description)
            return result

        return None

    def _parse_every_x_minutes(self, desc):
        """Parse 'every X minutes' pattern."""
        match = re.search(r'every\s+(\d+)\s+min', desc)
        if match:
            interval = int(match.group(1))
            if interval < 1 or interval > 59:
                return None
            return {
                "expression": f"*/{interval} * * * *",
                "explanation": f"Every {interval} minutes"
            }

        # "every minute"
        if "every minute" in desc:
            return {
                "expression": "* * * * *",
                "explanation": "Every minute"
            }

        # "every 5 mins", "every five minutes"
        match = re.search(r'every\s+(\w+)\s+min', desc)
        if match:
            word = match.group(1)
            if word in self.NUMBER_WORDS:
                interval = self.NUMBER_WORDS[word]
                return {
                    "expression": f"*/{interval} * * * *",
                    "explanation": f"Every {interval} minutes"
                }

        return None

    def _parse_every_x_hours(self, desc):
        """Parse 'every X hours' pattern."""
        match = re.search(r'every\s+(\d+)\s+hour', desc)
        if match:
            interval = int(match.group(1))
            if interval < 1 or interval > 23:
                return None
            return {
                "expression": f"0 */{interval} * * *",
                "explanation": f"Every {interval} hours at minute 0"
            }

        # "hourly"
        if "hourly" in desc:
            return {
                "expression": "0 * * * *",
                "explanation": "Every hour at minute 0"
            }

        # "every half hour"
        if "half hour" in desc:
            return {
                "expression": "*/30 * * * *",
                "explanation": "Every 30 minutes"
            }

        # "every quarter hour"
        if "quarter hour" in desc:
            return {
                "expression": "*/15 * * * *",
                "explanation": "Every 15 minutes"
            }

        return None

    def _parse_specific_time_weekdays(self, desc):
        """Parse 'at HH:MM on weekdays' pattern."""
        time_match = re.search(r'at\s+(\d{1,2}):(\d{2})', desc)
        if not time_match:
            time_match = re.search(r'at\s+(\d{1,2})\s*(am|pm)', desc)

        weekday_nums = []
        for day_name, day_num in self.WEEKDAY_MAP.items():
            if day_name in desc:
                weekday_nums.append(day_num)

        # Check for "weekday"/"weekdays" keyword = Mon-Fri
        if re.search(r'\bweekday', desc):
            weekday_nums = [1, 2, 3, 4, 5]

        if not weekday_nums:
            return None

        if not time_match:
            # Default to midnight
            hour, minute = 0, 0
        elif time_match.group(2) in ("am", "pm"):
            hour = int(time_match.group(1))
            minute = 0
            if time_match.group(2) == "pm" and hour != 12:
                hour += 12
            if time_match.group(2) == "am" and hour == 12:
                hour = 0
        else:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2))

        weekday_str = ",".join(str(d) for d in sorted(set(weekday_nums)))

        # Check for "weekdays" = Mon-Fri
        if "weekday" in desc:
            weekday_str = "1-5"

        day_names = []
        for d in sorted(set(weekday_nums)):
            for name, num in self.WEEKDAY_MAP.items():
                if num == d and len(name) > 2:
                    day_names.append(name.capitalize())
                    break

        return {
            "expression": f"{minute} {hour} * * {weekday_str}",
            "explanation": f"At {hour:02d}:{minute:02d} on {', '.join(day_names)}"
        }

    def _parse_specific_time_daily(self, desc):
        """Parse 'at HH:MM every day' or 'daily at HH:MM' pattern."""
        time_match = re.search(r'at\s+(\d{1,2}):(\d{2})', desc)
        if not time_match:
            time_match = re.search(r'at\s+(\d{1,2})\s*(am|pm)', desc)

        if not time_match:
            return None

        if time_match.group(2) in ("am", "pm"):
            hour = int(time_match.group(1))
            minute = 0
            if time_match.group(2) == "pm" and hour != 12:
                hour += 12
            if time_match.group(2) == "am" and hour == 12:
                hour = 0
        else:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2))

        period = ""
        if "every day" in desc or "daily" in desc:
            period = " every day"
        elif "midnight" in desc:
            hour, minute = 0, 0
            period = " at midnight"
        elif "noon" in desc:
            hour, minute = 12, 0
            period = " at noon"

        return {
            "expression": f"{minute} {hour} * * *",
            "explanation": f"At {hour:02d}:{minute:02d}{period}"
        }

    def _parse_time_range_weekdays(self, desc):
        """Parse 'every X minutes during 9-5 on weekdays' pattern."""
        # Check for time range
        range_match = re.search(
            r'(\d{1,2})\s*[-–to]+\s*(\d{1,2})', desc
        )
        if not range_match:
            return None

        # Check for weekdays
        if "weekday" not in desc and "mon" not in desc and "fri" not in desc:
            return None

        start_hour = int(range_match.group(1))
        end_hour = int(range_match.group(2))

        # Check for interval
        interval_match = re.search(r'every\s+(\d+)\s+min', desc)
        if interval_match:
            interval = int(interval_match.group(1))
            minute_field = f"*/{interval}"
        else:
            minute_field = "0"

        return {
            "expression": f"{minute_field} {start_hour}-{end_hour} * * 1-5",
            "explanation": f"Every {minute_field} minutes from {start_hour}:00 to {end_hour}:00 on weekdays"
        }

    def _parse_weekly_pattern(self, desc):
        """Parse 'every week on DAY at TIME' pattern."""
        if "week" not in desc:
            return None

        for day_name, day_num in self.WEEKDAY_MAP.items():
            if day_name in desc:
                time_match = re.search(r'at\s+(\d{1,2}):(\d{2})', desc)
                if time_match:
                    hour = int(time_match.group(1))
                    minute = int(time_match.group(2))
                else:
                    hour, minute = 0, 0

                full_name = day_name.capitalize() if len(day_name) > 2 else day_name
                return {
                    "expression": f"{minute} {hour} * * {day_num}",
                    "explanation": f"Every week on {full_name} at {hour:02d}:{minute:02d}"
                }

        return None

    def _parse_monthly_pattern(self, desc):
        """Parse 'every month on DAY at TIME' pattern."""
        if "month" not in desc:
            return None

        day_match = re.search(r'(\d{1,2})(?:st|nd|rd|th)?\s+day', desc)
        if not day_match:
            day_match = re.search(r'day\s+(\d{1,2})', desc)

        day = int(day_match.group(1)) if day_match else 1

        time_match = re.search(r'at\s+(\d{1,2}):(\d{2})', desc)
        if time_match:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2))
        else:
            hour, minute = 0, 0

        return {
            "expression": f"{minute} {hour} {day} * *",
            "explanation": f"Every month on day {day} at {hour:02d}:{minute:02d}"
        }

    def _parse_simple_patterns(self, desc):
        """Parse simple named patterns."""
        patterns = {
            "every minute": ("* * * * *", "Every minute"),
            "every 5 minutes": ("*/5 * * * *", "Every 5 minutes"),
            "every 10 minutes": ("*/10 * * * *", "Every 10 minutes"),
            "every 15 minutes": ("*/15 * * * *", "Every 15 minutes"),
            "every 30 minutes": ("*/30 * * * *", "Every 30 minutes"),
            "every hour": ("0 * * * *", "Every hour"),
            "every day": ("0 0 * * *", "Every day at midnight"),
            "every week": ("0 0 * * 0", "Every week on Sunday"),
            "every month": ("0 0 1 * *", "Every month on the 1st"),
            "every year": ("0 0 1 1 *", "Every year on Jan 1st"),
            "daily": ("0 0 * * *", "Daily at midnight"),
            "weekly": ("0 0 * * 0", "Weekly on Sunday"),
            "monthly": ("0 0 1 * *", "Monthly on the 1st"),
            "yearly": ("0 0 1 1 *", "Yearly on Jan 1st"),
            "annually": ("0 0 1 1 *", "Annually on Jan 1st"),
            "midnight": ("0 0 * * *", "At midnight every day"),
            "noon": ("0 12 * * *", "At noon every day"),
        }

        for pattern, (expr, explanation) in patterns.items():
            if pattern in desc:
                return {"expression": expr, "explanation": explanation}

        return None

    def _parse_time_of_day(self, desc):
        """Parse time-only descriptions like 'at 9am', 'at 17:30'."""
        # HH:MM format
        time_match = re.search(r'at\s+(\d{1,2}):(\d{2})', desc)
        if time_match:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2))
            if 0 <= hour <= 23 and 0 <= minute <= 59:
                return {
                    "expression": f"{minute} {hour} * * *",
                    "explanation": f"Every day at {hour:02d}:{minute:02d}"
                }

        # HHam/pm format
        time_match = re.search(r'at\s+(\d{1,2})\s*(am|pm)', desc)
        if time_match:
            hour = int(time_match.group(1))
            ampm = time_match.group(2)
            if ampm == "pm" and hour != 12:
                hour += 12
            if ampm == "am" and hour == 12:
                hour = 0
            return {
                "expression": f"0 {hour} * * *",
                "explanation": f"Every day at {hour:02d}:00"
            }

        return None

    def _generate_name(self, description):
        """Generate a suggested job name from the description."""
        # Take first 30 chars and capitalize
        words = description.split()[:5]
        name = " ".join(words)
        if len(description) > 30:
            name += "..."
        return name.capitalize()
