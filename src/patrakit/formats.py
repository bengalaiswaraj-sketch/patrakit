"""Value formatting shared by all renderers."""

from __future__ import annotations

import datetime
import math
import re
from decimal import Decimal, ROUND_HALF_UP
from typing import Any


def _is_nan_or_inf(value: Any) -> bool:
    if isinstance(value, float):
        return math.isnan(value) or math.isinf(value)
    if isinstance(value, Decimal):
        return value.is_nan() or value.is_infinite()
    return False


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        return False
    try:
        import pandas as pd
        if pd.isna(value):
            return True
    except (ImportError, TypeError, ValueError):
        pass
    return False


def _indian_grouping(integer_str: str) -> str:
    if len(integer_str) <= 3:
        return integer_str
    last_three = integer_str[-3:]
    rest = integer_str[:-3]
    groups = []
    while rest:
        groups.append(rest[-2:])
        rest = rest[:-2]
    groups.reverse()
    return ",".join(groups) + "," + last_three


_CURRENCY_SYMBOLS: dict[str, str] = {
    "USD": "$",
    "EUR": "€",
    "GBP": "£",
    "JPY": "¥",
    "INR": "₹",
    "CAD": "CA$",
    "AUD": "A$",
    "CNY": "¥",
}

_INDIAN_GROUPING_CURRENCIES = {"INR"}

_FORMAT_PATTERN = re.compile(r"^(text|integer|number|percent|currency|date)(?::(.+))?$")


def parse_format_spec(spec: str) -> tuple[str, str | None]:
    m = _FORMAT_PATTERN.match(spec)
    if not m:
        raise ValueError(f"Invalid format spec: '{spec}'. Expected text, integer, number:N, percent:N, currency:CODE, or date.")
    return m.group(1), m.group(2)


def format_value(value: Any, spec: str = "text") -> str:
    if _is_missing(value):
        return ""

    fmt_type, fmt_param = parse_format_spec(spec)

    if fmt_type == "text":
        return str(value)

    if _is_nan_or_inf(value):
        from patrakit.errors import ReportValidationError
        raise ReportValidationError(f"NaN and infinity are not allowed, got {value!r}")

    if fmt_type == "date":
        if isinstance(value, str):
            value = datetime.date.fromisoformat(value)
        if isinstance(value, datetime.datetime):
            value = value.date()
        if isinstance(value, datetime.date):
            return f"{value.day} {value.strftime('%b')} {value.year}"
        return str(value)

    if fmt_type == "integer":
        n = int(value)
        formatted = f"{abs(n):,}"
        return f"-{formatted}" if n < 0 else formatted

    if fmt_type == "number":
        decimals = int(fmt_param) if fmt_param else 2
        if isinstance(value, Decimal):
            quant = Decimal(10) ** -decimals
            rounded = value.quantize(quant, rounding=ROUND_HALF_UP)
            n_str = str(abs(rounded))
        else:
            n_str = f"{abs(float(value)):.{decimals}f}"
        parts = n_str.split(".")
        int_part = f"{int(parts[0]):,}"
        result = f"{int_part}.{parts[1]}" if len(parts) > 1 else int_part
        return f"-{result}" if float(value) < 0 else result

    if fmt_type == "percent":
        decimals = int(fmt_param) if fmt_param else 0
        pct = float(value) * 100
        formatted = f"{abs(pct):.{decimals}f}%"
        return f"-{formatted}" if pct < 0 else formatted

    if fmt_type == "currency":
        code = fmt_param or "USD"
        symbol = _CURRENCY_SYMBOLS.get(code, code + " ")
        if isinstance(value, Decimal):
            quant = Decimal("0.01")
            rounded = value.quantize(quant, rounding=ROUND_HALF_UP)
            abs_val = abs(rounded)
        else:
            abs_val = abs(float(value))
            rounded_f = round(abs_val, 2)
            abs_val = rounded_f

        int_part = int(abs_val)
        frac = f"{abs_val - int_part:.2f}"[1:]

        if code in _INDIAN_GROUPING_CURRENCIES:
            int_str = _indian_grouping(str(int_part))
        else:
            int_str = f"{int_part:,}"

        negative = (isinstance(value, Decimal) and value < 0) or (not isinstance(value, Decimal) and float(value) < 0)
        formatted = f"{symbol}{int_str}{frac}"
        return f"-{formatted}" if negative else formatted

    return str(value)


def excel_number_format(spec: str) -> str | None:
    fmt_type, fmt_param = parse_format_spec(spec)

    if fmt_type == "text":
        return "@"
    if fmt_type == "integer":
        return "#,##0"
    if fmt_type == "number":
        decimals = int(fmt_param) if fmt_param else 2
        return f"#,##0.{'0' * decimals}"
    if fmt_type == "percent":
        decimals = int(fmt_param) if fmt_param else 0
        return f"0.{'0' * decimals}%"
    if fmt_type == "currency":
        code = fmt_param or "USD"
        symbol = _CURRENCY_SYMBOLS.get(code, code + " ")
        if code in _INDIAN_GROUPING_CURRENCIES:
            return f'"{symbol}"#,##0.00'
        return f'"{symbol}"#,##0.00'
    if fmt_type == "date":
        return "D MMM YYYY"
    return None


def humanize_key(key: str) -> str:
    label = key.replace("_", " ").replace("-", " ")
    return label[0].upper() + label[1:] if label else label
