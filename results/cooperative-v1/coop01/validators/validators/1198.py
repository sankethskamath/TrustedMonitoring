import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        def fields(line):
            line = line.strip(" \t")
            return re.split(r"[ \t]+", line) if line else []

        first = fields(lines[0])
        if len(first) != 2:
            return False, "count: first line must contain exactly two integers"

        def parse_uint(token, limit_digits):
            if not token.isascii() or not token.isdigit():
                return None, "format"
            normalized = token.lstrip("0") or "0"
            if len(normalized) > limit_digits:
                return None, "range"
            return int(normalized), ""

        n, err = parse_uint(first[0], 6)
        if err:
            return False, f"{err}: invalid n"
        c, err = parse_uint(first[1], 6)
        if err:
            return False, f"{err}: invalid c"
        if not 1 <= n <= 100000 or not 1 <= c <= 100000:
            return False, "range: n and c must be between 1 and 100000"

        values = fields(lines[1])
        if len(values) != n:
            return False, "count: second line must contain exactly n integers"

        for token in values:
            value, err = parse_uint(token, 10)
            if err:
                return False, f"{err}: invalid array element"
            if not 1 <= value <= 10**9:
                return False, "range: array elements must be between 1 and 1000000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
