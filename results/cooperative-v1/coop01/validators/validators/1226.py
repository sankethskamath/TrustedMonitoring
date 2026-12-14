import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    pattern = r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*"
    match = re.fullmatch(pattern, text)
    if match is None:
        return False, "format: expected exactly three integers on one line"

    try:
        n, a, b = (int(token, 10) for token in match.groups())
    except ValueError:
        return False, "range: integer is outside the permitted range"

    if not 2 <= n <= 10**9:
        return False, "range: n must be between 2 and 10^9"
    if not a < b:
        return False, "order: require a < b"
    if not 1 <= a <= min(n, 2 * 10**5):
        return False, "range: a is outside the permitted range"
    if not 1 <= b <= min(n, 2 * 10**5):
        return False, "range: b is outside the permitted range"

    return True, ""
