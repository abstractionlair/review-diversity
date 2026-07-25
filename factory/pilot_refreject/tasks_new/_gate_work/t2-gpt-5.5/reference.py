__all__ = ["add_months"]


def add_months(date_string: str, months: int) -> str:
    if not isinstance(date_string, str):
        raise TypeError("date_string must be a str")
    if isinstance(months, bool) or not isinstance(months, int):
        raise TypeError("months must be an int")

    year, month, day = _parse_iso_date(date_string)

    month_index = (year - 1) * 12 + (month - 1) + months
    min_index = 0
    max_index = (9999 - 1) * 12 + 11

    if month_index < min_index or month_index > max_index:
        raise ValueError("resulting year is outside 0001..9999")

    target_year = month_index // 12 + 1
    target_month = month_index % 12 + 1
    target_day = min(day, _days_in_month(target_year, target_month))

    return f"{target_year:04d}-{target_month:02d}-{target_day:02d}"


def _parse_iso_date(date_string: str) -> tuple[int, int, int]:
    if (
        len(date_string) != 10
        or date_string[4] != "-"
        or date_string[7] != "-"
        or not date_string[:4].isdigit()
        or not date_string[5:7].isdigit()
        or not date_string[8:10].isdigit()
    ):
        raise ValueError("date_string must be in exact YYYY-MM-DD format")

    year = int(date_string[:4])
    month = int(date_string[5:7])
    day = int(date_string[8:10])

    if year < 1 or year > 9999:
        raise ValueError("year must be in 0001..9999")
    if month < 1 or month > 12:
        raise ValueError("month must be in 01..12")

    max_day = _days_in_month(year, month)
    if day < 1 or day > max_day:
        raise ValueError("invalid day for month")

    return year, month, day


def _days_in_month(year: int, month: int) -> int:
    if month == 2:
        return 29 if _is_leap_year(year) else 28
    if month in (4, 6, 9, 11):
        return 30
    return 31


def _is_leap_year(year: int) -> bool:
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
