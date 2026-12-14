import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        lines = text.split("\n")
        if lines and lines[-1] == "" and text.endswith("\n"):
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        def fields(line: str) -> list[str]:
            line = line.strip(" \t")
            return re.split(r"[ \t]+", line) if line else []

        def is_ascii_integer(token: str) -> bool:
            return re.fullmatch(r"[0-9]+", token) is not None

        def bounded_value(token: str, limit: int) -> int | None:
            digits = token.lstrip("0") or "0"
            bound = str(limit)
            if len(digits) > len(bound) or (
                len(digits) == len(bound) and digits > bound
            ):
                return None
            return int(digits)

        header = fields(lines[0])
        if len(header) != 3 or not all(is_ascii_integer(t) for t in header):
            return False, "format: first line must contain three ASCII integers"

        n = bounded_value(header[0], 100_000)
        x = bounded_value(header[1], 7)
        y = bounded_value(header[2], 7)
        if n is None or n < 1:
            return False, "range: n must be between 1 and 100000"
        if x is None or y is None:
            return False, "range: x and y must be between 0 and 7"

        values = fields(lines[1])
        if len(values) != n:
            return False, "count: second line must contain exactly n integers"
        if not all(is_ascii_integer(t) for t in values):
            return False, "format: rain amounts must be ASCII integers"

        seen = set()
        for token in values:
            value = bounded_value(token, 1_000_000_000)
            if value is None or value < 1:
                return False, "range: rain amounts must be between 1 and 1000000000"
            if value in seen:
                return False, "distinctness: rain amounts must be distinct"
            seen.add(value)

        return True, ""
    except Exception:
        return False, "format: malformed input"
