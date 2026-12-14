def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    if re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+){4}[ \t]*", text) is None:
        return False, "format: expected five integers on one line"

    a, b, w, x, c = map(int, re.findall(r"[0-9]+", text))

    if not 1 <= a <= 2_000_000_000:
        return False, "range: a must be between 1 and 2000000000"
    if not 1 <= w <= 1000:
        return False, "range: w must be between 1 and 1000"
    if not 0 <= b < w:
        return False, "range: b must satisfy 0 <= b < w"
    if not 0 < x < w:
        return False, "range: x must satisfy 0 < x < w"
    if not 1 <= c <= 2_000_000_000:
        return False, "range: c must be between 1 and 2000000000"

    return True, ""
