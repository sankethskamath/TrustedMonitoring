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
            lines.pop()  # Allow one ordinary trailing newline.

        if not lines:
            return False, "format: missing header"

        header = re.fullmatch(
            r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*",
            lines[0],
        )
        if header is None:
            return False, "format: header must contain exactly two integers"

        def bounded_integer(token: str, limit: int) -> int:
            negative = token.startswith("-")
            start = 1 if token[:1] in "+-" else 0
            value = 0
            for char in token[start:]:
                value = min(limit + 1, value * 10 + ord(char) - ord("0"))
            return -value if negative else value

        p = bounded_integer(header.group(1), 300)
        n = bounded_integer(header.group(2), 300)
        if not 2 <= p <= 300 or not 2 <= n <= 300:
            return False, "range: p and n must be between 2 and 300"

        if len(lines) != n + 1:
            return False, "count: expected exactly n number lines"

        for i, line in enumerate(lines[1:], start=1):
            match = re.fullmatch(r"[ \t]*([+-]?[0-9]+)[ \t]*", line)
            if match is None:
                return False, f"format: line {i + 1} must contain exactly one integer"
            x = bounded_integer(match.group(1), 1_000_000_000)
            if not 0 <= x <= 1_000_000_000:
                return False, f"range: x on line {i + 1} must be between 0 and 10^9"

        return True, ""
    except Exception:
        return False, "format: malformed input"
