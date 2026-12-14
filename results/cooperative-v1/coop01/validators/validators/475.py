import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text
        if text.endswith("\r\n"):
            text = text[:-2]
        elif text.endswith("\n"):
            text = text[:-1]

        match = re.fullmatch(
            r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]+([0-9]+)[ \t]*",
            text,
            flags=re.ASCII,
        )
        if match is None:
            return False, "format: expected one line with exactly three ASCII integers"

        n, m, k = map(int, match.groups())
        if not (1 <= n <= 2000 and 1 <= m <= 2000):
            return False, "range: n and m must be between 1 and 2000"
        if not (0 <= k <= n - 1):
            return False, "range: k must be between 0 and n-1"

        return True, ""
    except Exception:
        return False, "format: malformed input"
