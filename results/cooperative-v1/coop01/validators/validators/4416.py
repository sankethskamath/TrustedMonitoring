import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        if "\r" in input_text.replace("\r\n", ""):
            return False, "format: invalid line ending"
        text = input_text.replace("\r\n", "\n")
        lines = text.split("\n")
        if lines and lines[-1] == "" and text.endswith("\n"):
            lines.pop()

        integer = r"[+-]?[0-9]+"
        first = re.fullmatch(r"[ \t]*(" + integer + r")[ \t]+(" + integer + r")[ \t]*", lines[0])
        if first is None:
            return False, "format: first line must contain two integers"

        try:
            n, k = map(int, first.groups())
        except ValueError:
            return False, "range: n and k are too large"

        if not 1 <= n <= 200000:
            return False, "range: n must be between 1 and 200000"
        if not 1 <= k <= n:
            return False, "range: k must be between 1 and n"
        if len(lines) != n + 1:
            return False, "count: expected exactly n book lines"

        row_pattern = re.compile(
            r"[ \t]*(" + integer + r")[ \t]+(" + integer + r")[ \t]+(" + integer + r")[ \t]*"
        )
        for i, line in enumerate(lines[1:], 1):
            match = row_pattern.fullmatch(line)
            if match is None:
                return False, f"format: book line {i} must contain three integers"
            try:
                t, a, b = map(int, match.groups())
            except ValueError:
                return False, f"range: values on book line {i} are too large"
            if not 1 <= t <= 10000:
                return False, f"range: reading time on book line {i} must be between 1 and 10000"
            if a not in (0, 1) or b not in (0, 1):
                return False, f"range: preferences on book line {i} must be 0 or 1"

        return True, ""
    except Exception:
        return False, "format: malformed input"
