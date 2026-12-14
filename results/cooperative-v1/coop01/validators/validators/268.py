import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        line_pattern = r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*"
        if any(re.fullmatch(line_pattern, line) is None for line in lines):
            return False, "format: expected ASCII integers separated by spaces"

        header = re.findall(r"[+-]?[0-9]+", lines[0])
        values = re.findall(r"[+-]?[0-9]+", lines[1])
        if len(header) != 3:
            return False, "count: expected three header integers"

        try:
            n, k, d = (int(token) for token in header)
        except ValueError:
            return False, "range: header integer is too large"

        if not (1 <= n <= 500_000):
            return False, "range: n must be between 1 and 500000"
        if not (1 <= k <= n):
            return False, "range: k must be between 1 and n"
        if not (0 <= d <= 10**9):
            return False, "range: d must be between 0 and 1000000000"
        if len(values) != n:
            return False, "count: expected exactly n saturation values"

        try:
            for token in values:
                value = int(token)
                if not (1 <= value <= 10**9):
                    return False, "range: saturation values must be between 1 and 1000000000"
        except ValueError:
            return False, "range: saturation value is too large"

        return True, ""
    except Exception:
        return False, "format: malformed input"
