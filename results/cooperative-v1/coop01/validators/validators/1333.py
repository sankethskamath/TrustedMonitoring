def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*", text
    )
    if match is None:
        return False, "format: expected two integers on one line"

    def bounded_value(token):
        digits = token.lstrip("+-").lstrip("0") or "0"
        negative = token.startswith("-") and digits != "0"
        if negative or len(digits) > 2:
            return None
        value = int(digits)
        return value if 3 <= value <= 50 else None

    n = bounded_value(match.group(1))
    m = bounded_value(match.group(2))
    if n is None or m is None:
        return False, "range: n and m must be between 3 and 50"
    if n % 2 == 0:
        return False, "promise: n must be odd"

    return True, ""
