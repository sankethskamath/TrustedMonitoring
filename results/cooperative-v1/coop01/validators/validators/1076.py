import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text
        if text.endswith("\r\n"):
            text = text[:-2]
        elif text.endswith("\n"):
            text = text[:-1]

        match = re.fullmatch(r"[ \t]*([+]?[0-9]+)[ \t]+([+]?[0-9]+)[ \t]*", text)
        if match is None:
            return False, "format: expected one line containing two integers"

        n, m = map(int, match.groups())
        if not 1 <= n <= 2_000_000 or not 1 <= m <= 2_000_000:
            return False, "range: n and m must be between 1 and 2000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
