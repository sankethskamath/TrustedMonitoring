import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "" and text.endswith("\n"):
            lines.pop()

        def parse_integer_line(line: str, expected: int):
            if not re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", line):
                return None
            values = [int(token) for token in re.findall(r"[0-9]+", line)]
            return values if len(values) == expected else None

        if len(lines) < 2:
            return False, "format: expected dimensions and speeds"

        dims = parse_integer_line(lines[0], 3)
        if dims is None:
            return False, "format: invalid dimensions line"
        n, m, p = dims
        if not (1 <= n <= 1000 and 1 <= m <= 1000 and 1 <= p <= 9):
            return False, "range: dimensions or player count out of bounds"

        speeds = parse_integer_line(lines[1], p)
        if speeds is None:
            return False, "format: invalid speeds line"
        if any(not (1 <= speed <= 10**9) for speed in speeds):
            return False, "range: speed out of bounds"

        if len(lines) != n + 2:
            return False, "count: expected exactly n grid rows"

        seen = [False] * (p + 1)
        allowed = {".", "#"} | {str(i) for i in range(1, p + 1)}
        for row in lines[2:]:
            if len(row) != m:
                return False, "format: grid row has incorrect width"
            for cell in row:
                if cell not in allowed:
                    return False, "alphabet: invalid grid symbol"
                if cell != "." and cell != "#":
                    seen[ord(cell) - ord("0")] = True

        if not all(seen[1:]):
            return False, "promise: every player must have at least one castle"

        return True, ""
    except Exception:
        return False, "format: malformed input"
