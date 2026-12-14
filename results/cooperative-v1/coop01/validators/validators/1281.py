import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two input lines"

        def tokens(line):
            return re.findall(r"[^ \t]+", line)

        def parse_uint(token, field):
            if not token or any(ch < "0" or ch > "9" for ch in token):
                return None, f"alphabet: {field} must be an ASCII decimal integer"
            normalized = token.lstrip("0") or "0"
            if len(normalized) > 10:
                return None, f"range: {field} is out of range"
            return int(normalized), ""

        first = tokens(lines[0])
        if len(first) != 2:
            return False, "count: first line must contain exactly two integers"

        n, error = parse_uint(first[0], "n")
        if error:
            return False, error
        k, error = parse_uint(first[1], "k")
        if error:
            return False, error
        if not 1 <= n <= 200000:
            return False, "range: n must be between 1 and 200000"
        if not 1 <= k <= 30:
            return False, "range: k must be between 1 and 30"

        values = tokens(lines[1])
        if len(values) != n:
            return False, "count: second line must contain exactly n integers"

        limit = (1 << k) - 1
        for i, token in enumerate(values, 1):
            value, error = parse_uint(token, f"a[{i}]")
            if error:
                return False, error
            if value > limit:
                return False, f"range: a[{i}] must be a k-bit integer"

        return True, ""
    except Exception:
        return False, "format: malformed input"
