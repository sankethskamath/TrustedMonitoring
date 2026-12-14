import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    match = re.fullmatch(r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*", text)
    if match is None:
        return False, "format: expected two space-separated integers on one line"

    def parse_bounded(token: str) -> tuple[int, bool]:
        negative = token.startswith("-")
        digits = token[1:] if token[:1] in "+-" else token
        digits = digits.lstrip("0") or "0"
        if len(digits) > 7:
            return 0, True
        value = int(digits)
        return (-value if negative else value), value > 1_000_000

    n, n_too_large = parse_bounded(match.group(1))
    m, m_too_large = parse_bounded(match.group(2))
    if n < 0 or m < 0 or n_too_large or m_too_large:
        return False, "range: n and m must be between 0 and 1000000"
    if n + m == 0:
        return False, "range: n + m must be positive"

    return True, ""
