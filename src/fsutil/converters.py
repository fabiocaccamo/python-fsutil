from __future__ import annotations

import re

SIZE_UNITS = ["bytes", "KB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB"]


def convert_size_bytes_to_string(size: int) -> str:
    """
    Convert the given size bytes to string using the right unit suffix.
    """
    size_num = float(size)
    units = SIZE_UNITS
    factor = 0
    factor_limit = len(units) - 1
    while (size_num >= 1024) and (factor < factor_limit):
        size_num /= 1024
        factor += 1
    decimals = 2 if (factor > 1) else 0
    if (factor < factor_limit) and (float(f"{size_num:.{decimals}f}") >= 1024):
        # rounding up to 1024 of the current unit means the
        # size belongs to the next unit (eg. 1024 KB -> 1.00 MB)
        size_num /= 1024
        factor += 1
        decimals = 2 if (factor > 1) else 0
    size_units = units[factor]
    size_str = f"{size_num:.{decimals}f} {size_units}"
    return size_str


def convert_size_string_to_bytes(size: str) -> float | int:
    """
    Convert the given size string to bytes.
    """
    units = [item.lower() for item in SIZE_UNITS]
    # amount and unit, optionally separated by whitespace
    pattern = rf"\s*(.+?)\s*({'|'.join(SIZE_UNITS)})\b"
    size_match = re.match(pattern, size, re.IGNORECASE)
    if not size_match:
        raise ValueError(f"Invalid size string: {size!r}")
    amount = float(size_match.group(1))
    unit = size_match.group(2)
    factor = units.index(unit.lower())
    if not factor:
        return amount
    return int((1024**factor) * amount)
