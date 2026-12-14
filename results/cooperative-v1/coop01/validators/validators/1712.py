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
        header_pattern = r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+){2}[ \t]*"
        if not lines or re.fullmatch(header_pattern, lines[0]) is None:
            return False, "format: expected three integers on the first line"

        def bounded_integer(token: str, maximum: int):
            digits = token.lstrip("+-").lstrip("0") or "0"
            if len(digits) > len(str(maximum)):
                return None
            value = int(digits)
            if token.startswith("-"):
                value = -value
            if not 1 <= value <= maximum:
                return None
            return value

        n_token, x_token, y_token = lines[0].split()
        n = bounded_integer(n_token, 10**5)
        x = bounded_integer(x_token, 10**6)
        y = bounded_integer(y_token, 10**6)
        if n is None or x is None or y is None:
            return False, "range: n, x, or y is outside its allowed range"

        if len(lines) != n + 1:
            return False, "count: expected exactly n lines of monster hit counts"

        for i, line in enumerate(lines[1:], 1):
            if re.fullmatch(r"[ \t]*[+-]?[0-9]+[ \t]*", line) is None:
                return False, f"format: expected one integer on line {i + 1}"
            value = bounded_integer(line.split()[0], 10**9)
            if value is None:
                return False, f"range: a_{i} is outside its allowed range"

        return True, ""
    except Exception:
        return False, "format: malformed input"
