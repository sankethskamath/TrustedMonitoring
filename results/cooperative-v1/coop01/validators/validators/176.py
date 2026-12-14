import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    match = re.fullmatch(r"(-?[0-9]+) +(-?[0-9]+) +(-?[0-9]+)", text)
    if match is None:
        return False, "format: expected three space-separated integers on one line"

    k, a, b = map(int, match.groups())
    if not 1 <= k <= 10**18:
        return False, "range: k must be between 1 and 10^18"
    if not -10**18 <= a <= 10**18 or not -10**18 <= b <= 10**18:
        return False, "range: a and b must be between -10^18 and 10^18"
    if a > b:
        return False, "order: a must not exceed b"

    return True, ""
