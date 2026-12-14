import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")

        def parse_line(line: str, expected: int):
            if not re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", line):
                return None
            values = [int(token) for token in line.split()]
            return values if len(values) == expected else None

        first = parse_line(lines[0], 3)
        if first is None:
            return False, "format: first line must contain exactly three integers"

        n, r, avg = first
        if not 1 <= n <= 10**5:
            return False, "range: n must be between 1 and 100000"
        if not 1 <= r <= 10**9:
            return False, "range: r must be between 1 and 1000000000"
        if not 1 <= avg <= min(r, 10**6):
            return False, "range: avg is outside its allowed range"

        if len(lines) != n + 1:
            return False, "count: expected exactly n exam lines"

        for i, line in enumerate(lines[1:], 1):
            values = parse_line(line, 2)
            if values is None:
                return False, f"format: exam line {i} must contain exactly two integers"
            a, b = values
            if not 1 <= a <= r:
                return False, f"range: grade on exam line {i} is outside 1..r"
            if not 1 <= b <= 10**6:
                return False, f"range: essay cost on exam line {i} is outside 1..1000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
