def validate(input_text: str) -> tuple[bool, str]:
    try:
        import re

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        def tokens(line: str) -> list[str] | None:
            stripped = line.strip(" \t")
            if not stripped:
                return None
            return re.split(r"[ \t]+", stripped)

        def integer(token: str, limit: int) -> int | None:
            if not token:
                return None
            start = 1 if token[0] in "+-" else 0
            digits = token[start:]
            if not digits or any(c < "0" or c > "9" for c in digits):
                return None
            normalized = digits.lstrip("0") or "0"
            if len(normalized) > len(str(limit)):
                return limit + 1
            value = int(normalized)
            return -value if start and token[0] == "-" else value

        first = tokens(lines[0])
        if first is None or len(first) != 1:
            return False, "format: expected N on the first line"
        n = integer(first[0], 200000)
        if n is None:
            return False, "format: invalid integer N"
        if not 1 <= n <= 200000:
            return False, "range: N must be between 1 and 200000"

        values = tokens(lines[1])
        if values is None or len(values) != n:
            return False, "count: expected exactly N values on the second line"
        for token in values:
            value = integer(token, 1000000000)
            if value is None:
                return False, "format: invalid integer in sequence"
            if not 1 <= value <= 1000000000:
                return False, "range: sequence values must be between 1 and 1000000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
