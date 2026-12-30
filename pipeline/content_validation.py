import calendar
import datetime
import math
import re
from collections.abc import Mapping
from typing import Any, Optional

from pipeline.config import load_site_config

_EXPENSE_LIST_KEYS = (
    "adulting_fees",
    "Adulting fees",
    "Adulting Fees",
    "Adulting",
    "rental",
)
_EXPENSE_AMOUNT_KEYS = (
    "rental",
    "Adulting fees",
    "adulting_fees",
    "Adulting Fees",
    "Adulting",
    "utilities",
    "Household contribution",
    "household_contribution",
    "Household Contribution",
    "petrol",
)


def _is_valid_amount(value: Any) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        try:
            return math.isfinite(float(value))
        except (OverflowError, ValueError):
            return False
    if isinstance(value, str):
        normalized = value.split("#", 1)[0].strip().replace(",", "")
        normalized = re.sub(r"(?i)^RM\s*", "", normalized)
        try:
            return math.isfinite(float(normalized))
        except ValueError:
            return False
    return False


def _validate_expense_list(
    value: Any, key: str, errors: list[str]
) -> None:
    if not isinstance(value, list):
        errors.append(f"expenses.{key} must be a list.")
        return

    for index, item in enumerate(value, start=1):
        location = f"expenses.{key}[{index}]"
        if not isinstance(item, Mapping):
            errors.append(f"{location} must be an object.")
            continue
        if not isinstance(item.get("label"), str):
            errors.append(f"{location}.label must be text.")
        if "amount" not in item or not _is_valid_amount(item.get("amount")):
            errors.append(f"{location}.amount must be a finite number.")
        day = item.get("day")
        if day is not None and not (isinstance(day, str) and not day.strip()):
            day_text = str(day)
            if (
                isinstance(day, bool)
                or not day_text.isdigit()
                or len(day_text) > 2
                or not 1 <= int(day_text) <= 31
            ):
                errors.append(f"{location}.day must be a day from 1 to 31.")
        for note_key in ("note", "comment"):
            if note_key in item and not isinstance(item[note_key], str):
                errors.append(f"{location}.{note_key} must be text.")


def validate_month_content(
    frontmatter: Mapping[str, Any],
    body: str,
    filename: str,
    expense_categories: Optional[Mapping[str, Any]] = None,
) -> list[str]:
    """Checks the supported monthly frontmatter and date/expense value shapes."""
    if expense_categories is None:
        expense_categories = load_site_config()["expense_categories"]
    errors = []
    filename_match = re.fullmatch(r"(\d{4})-(\d{2})\.md", filename)
    if not filename_match:
        errors.append(f"Filename '{filename}' must follow YYYY-MM.md.")

    year = frontmatter.get("year")
    month = frontmatter.get("month")
    if isinstance(year, bool) or not isinstance(year, int):
        errors.append("Frontmatter year must be an integer.")
    if isinstance(month, bool) or not isinstance(month, int) or not 1 <= month <= 12:
        errors.append("Frontmatter month must be an integer from 1 to 12.")

    if filename_match and isinstance(year, int) and not isinstance(year, bool):
        expected_year, expected_month = map(int, filename_match.groups())
        if year != expected_year:
            errors.append(f"Frontmatter year must match filename year {expected_year}.")
        if isinstance(month, int) and not isinstance(month, bool) and month != expected_month:
            errors.append(f"Frontmatter month must match filename month {expected_month}.")

    slug = frontmatter.get("slug")
    filename_slug = (
        f"{filename_match.group(1)}-{filename_match.group(2)}"
        if filename_match
        else ""
    )
    if slug is not None and not isinstance(slug, str):
        errors.append("Frontmatter slug must be text.")
    elif slug and filename_match and slug != filename_slug:
        errors.append(f"Frontmatter slug must match filename '{filename_slug}'.")

    for key in ("title", "intro_text"):
        if key in frontmatter and not isinstance(frontmatter[key], str):
            errors.append(f"Frontmatter {key} must be text.")
    nom_nom_days_key = "nom_nom_days" if "nom_nom_days" in frontmatter else "food_days"
    if nom_nom_days_key in frontmatter:
        value = frontmatter[nom_nom_days_key]
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            errors.append(f"Frontmatter {nom_nom_days_key} must be a non-negative integer.")

    reasons = frontmatter.get("reasons", [])
    if isinstance(reasons, list):
        if any(not isinstance(reason, str) for reason in reasons):
            errors.append("Frontmatter reasons must contain only text values.")
    elif not isinstance(reasons, str):
        errors.append("Frontmatter reasons must be text or a list of text values.")

    for section, fields in (
        ("archive", ("era", "teaser", "image")),
        ("outro", ("title", "image", "prose")),
    ):
        value = frontmatter.get(section, {})
        if not isinstance(value, Mapping):
            errors.append(f"Frontmatter {section} must be an object.")
            continue
        for field in fields:
            if field in value and not isinstance(value[field], str):
                errors.append(f"Frontmatter {section}.{field} must be text.")

    expenses = frontmatter.get("expenses", {})
    if not isinstance(expenses, Mapping):
        errors.append("Frontmatter expenses must be an object.")
    else:
        supported_expense_keys = (
            set(_EXPENSE_AMOUNT_KEYS)
            | set(_EXPENSE_LIST_KEYS)
            | set(expense_categories)
        )
        for key in expenses:
            if key not in supported_expense_keys:
                errors.append(
                    f"expenses.{key} is not a configured expense category or "
                    "supported monthly expense field."
                )

        for key in _EXPENSE_AMOUNT_KEYS:
            if key not in expenses:
                continue
            value = expenses[key]
            if key in _EXPENSE_LIST_KEYS and isinstance(value, list):
                continue
            if isinstance(value, Mapping):
                if "amount" not in value or not _is_valid_amount(value.get("amount")):
                    errors.append(f"expenses.{key}.amount must be a finite number.")
                for note_key in ("note", "comment"):
                    if note_key in value and not isinstance(value[note_key], str):
                        errors.append(f"expenses.{key}.{note_key} must be text.")
            elif not _is_valid_amount(value):
                errors.append(f"expenses.{key} must be a finite number.")

        for key in _EXPENSE_LIST_KEYS:
            if key in expenses and isinstance(expenses[key], list):
                _validate_expense_list(expenses[key], key, errors)

        for key in expense_categories:
            if key in expenses:
                _validate_expense_list(expenses[key], key, errors)

    seen_dates = set()
    date_header = re.compile(r"^##\s+(\S+)\s+\(([^)]*)\)\s*$")
    for line_number, line in enumerate(body.splitlines(), start=1):
        if not line.startswith("## "):
            continue
        match = date_header.fullmatch(line)
        if not match:
            errors.append(f"Body line {line_number}: date heading must use '## YYYY-MM-DD (Weekday)'.")
            continue
        date_text, weekday = match.groups()
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_text):
            errors.append(f"Body line {line_number}: '{date_text}' must use YYYY-MM-DD format.")
            continue
        try:
            date = datetime.date.fromisoformat(date_text)
        except ValueError:
            errors.append(f"Body line {line_number}: '{date_text}' is not a valid date.")
            continue
        if isinstance(year, int) and not isinstance(year, bool) and isinstance(month, int) and not isinstance(month, bool):
            if date.year != year or date.month != month:
                errors.append(f"Body line {line_number}: date {date_text} is outside this month.")
        if date_text in seen_dates:
            errors.append(f"Body line {line_number}: date {date_text} appears more than once.")
        seen_dates.add(date_text)
        expected_weekdays = (calendar.day_name[date.weekday()], calendar.day_abbr[date.weekday()])
        if weekday.casefold() not in {name.casefold() for name in expected_weekdays}:
            errors.append(f"Body line {line_number}: weekday '{weekday}' does not match {date_text}.")

    return errors
