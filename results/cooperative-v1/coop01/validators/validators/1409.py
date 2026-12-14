import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        if len(lines) != 2:
            return False, "format: expected exactly two input lines"

        tokens_by_line = []
        for line in lines:
            if line.endswith("\r"):
                line = line[:-1]
            if not re.fullmatch(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*", line):
                return False, "format: malformed integer line"
            tokens_by_line.append(re.findall(r"[+-]?[0-9]+", line))

        if len(tokens_by_line[0]) != 2:
            return False, "format: first line must contain exactly two integers"

        def parse_integer(token: str) -> int:
            negative = token.startswith("-")
            digits = token[1:] if token[:1] in "+-" else token
            digits = digits.lstrip("0") or "0"
            if len(digits) > 6:
                return -1_000_000 if negative else 1_000_000
            value = int(digits)
            return -value if negative else value

        n, k = map(parse_integer, tokens_by_line[0])
        if not 1 <= n <= 2000:
            return False, "range: n must be between 1 and 2000"
        if not 1 <= k <= 5:
            return False, "range: k must be between 1 and 5"

        values = tokens_by_line[1]
        if len(values) != n:
            return False, "count: expected exactly n participation counts"

        for token in values:
            value = parse_integer(token)
            if not 0 <= value <= 5:
                return False, "range: participation counts must be between 0 and 5"

        return True, ""
    except Exception:
        return False, "format: malformed input"
