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

        pattern = r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*"
        if any(re.fullmatch(pattern, line) is None for line in lines):
            return False, "format: expected space-separated ASCII integers"

        first = lines[0].split()
        if len(first) != 2:
            return False, "count: first line must contain two integers"
        try:
            n, m = map(int, first)
        except ValueError:
            return False, "range: integer is too large"

        if not 1 <= n <= 10**5:
            return False, "range: n must be between 1 and 100000"
        if not 2 <= m <= 10**9:
            return False, "range: M must be between 2 and 1000000000"

        values = lines[1].split()
        if len(values) != n:
            return False, "count: second line must contain exactly n integers"
        try:
            a = [int(value) for value in values]
        except ValueError:
            return False, "range: integer is too large"

        previous = 0
        for value in a:
            if not 0 < value < m:
                return False, "range: every program moment must be strictly between 0 and M"
            if value <= previous:
                return False, "order: program moments must be strictly increasing"
            previous = value

        return True, ""
    except Exception:
        return False, "format: malformed input"
