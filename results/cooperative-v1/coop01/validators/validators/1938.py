import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        if not lines:
            return False, "format: missing first line"

        first = re.fullmatch(r"[ \t]*(-?[0-9]+)[ \t]+(-?[0-9]+)[ \t]*", lines[0])
        if first is None:
            return False, "format: first line must contain exactly two integers"

        n, k = map(int, first.groups())
        if not (1 <= k <= n <= 200_000):
            return False, "range: require 1 <= k <= n <= 200000"

        if len(lines) != n + 1:
            return False, "count: expected exactly n interval lines"

        for i, line in enumerate(lines[1:], 1):
            match = re.fullmatch(r"[ \t]*(-?[0-9]+)[ \t]+(-?[0-9]+)[ \t]*", line)
            if match is None:
                return False, f"format: interval line {i} must contain exactly two integers"
            left, right = map(int, match.groups())
            if not (-1_000_000_000 <= left <= 1_000_000_000):
                return False, f"range: left endpoint on interval line {i}"
            if not (-1_000_000_000 <= right <= 1_000_000_000):
                return False, f"range: right endpoint on interval line {i}"
            if left > right:
                return False, f"order: left endpoint exceeds right endpoint on interval line {i}"

        return True, ""
    except Exception:
        return False, "format: malformed input"
