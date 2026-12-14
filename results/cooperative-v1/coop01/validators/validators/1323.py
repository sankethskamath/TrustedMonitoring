import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str) or not input_text.isascii():
            return False, "format: input must contain ASCII characters"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "" and text.endswith("\n"):
            lines.pop()
        if len(lines) != 3:
            return False, "count: expected exactly three input lines"

        def fields(line: str) -> list[str]:
            stripped = line.strip(" \t")
            return re.split(r"[ \t]+", stripped) if stripped else []

        def parse_integer(token: str) -> int | None:
            if not token:
                return None
            digits = token
            if token[0] in "+-":
                digits = token[1:]
            if not digits or any(ch < "0" or ch > "9" for ch in digits):
                return None

            significant = digits.lstrip("0")
            if len(significant) > 10:
                return None
            value = int(significant or "0")
            return -value if token[0] == "-" else value

        first = fields(lines[0])
        if len(first) != 2:
            return False, "count: first line must contain exactly two integers"

        counts = []
        for token in first:
            value = parse_integer(token)
            if value is None:
                return False, "format: invalid integer on first line"
            if not 1 <= value <= 100_000:
                return False, "range: m and n must be between 1 and 100000"
            counts.append(value)

        for line, expected, name in (
            (lines[1], counts[0], "first"),
            (lines[2], counts[1], "second"),
        ):
            values = fields(line)
            if len(values) != expected:
                return False, f"count: {name} cluster must contain exactly {expected} integers"
            for token in values:
                value = parse_integer(token)
                if value is None:
                    return False, f"format: invalid integer in {name} cluster"
                if not 1 <= value <= 1_000_000_000:
                    return False, f"range: {name} cluster values must be between 1 and 1000000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
