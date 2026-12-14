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
            return False, "format: expected integer tokens"

        first = lines[0].split()
        if len(first) != 2:
            return False, "count: first line must contain two integers"
        n, h = map(int, first)
        if not 1 <= n <= 1000 or not 1 <= h <= 1000:
            return False, "range: n and h must be between 1 and 1000"

        heights = lines[1].split()
        if len(heights) != n:
            return False, "count: second line must contain n heights"
        if any(not 1 <= int(value) <= 2 * h for value in heights):
            return False, "range: each height must be between 1 and 2h"

        return True, ""
    except Exception:
        return False, "format: malformed input"
