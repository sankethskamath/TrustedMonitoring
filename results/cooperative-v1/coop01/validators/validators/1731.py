import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*",
        text,
        flags=re.ASCII,
    )
    if match is None:
        return False, "format: expected two integers on one line"

    values = []
    for token in match.groups():
        sign = -1 if token.startswith("-") else 1
        digits = token[1:] if token[:1] in "+-" else token
        significant = digits.lstrip("0") or "0"
        if len(significant) > 4:
            values.append(None)
        else:
            values.append(sign * int(significant))

    n, m = values
    if n is None or not 1 <= n <= 1000:
        return False, "range: n must be between 1 and 1000"
    if m is None or not 1 <= m <= 10:
        return False, "range: m must be between 1 and 10"
    return True, ""
