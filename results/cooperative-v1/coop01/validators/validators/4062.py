import re


def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one input line"

    if re.fullmatch(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+){3}[ \t]*", text) is None:
        return False, "format: expected four ASCII integers on one line"

    try:
        a, b, c, d = map(int, text.split())
    except Exception:
        return False, "format: malformed integer"

    if not (-10**9 <= a <= 10**9 and -10**9 <= b <= 10**9):
        return False, "range: a and b must be between -10^9 and 10^9"
    if not (-10**9 <= c <= 10**9 and -10**9 <= d <= 10**9):
        return False, "range: c and d must be between -10^9 and 10^9"
    if a > b:
        return False, "order: a must be at most b"
    if c > d:
        return False, "order: c must be at most d"

    return True, ""
