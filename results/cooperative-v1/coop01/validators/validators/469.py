import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: expected text input"

    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*(?:\r?\n)?",
        input_text,
    )
    if match is None:
        return False, "format: expected exactly two integers on one line"

    for token in match.groups():
        digits = token.lstrip("+-").lstrip("0") or "0"
        negative = token.startswith("-")
        if negative or len(digits) > 8 or (len(digits) == 8 and digits > "10000000"):
            return False, "range: r and h must be between 1 and 10^7"
        value = int(digits)
        if not 1 <= value <= 10**7:
            return False, "range: r and h must be between 1 and 10^7"

    return True, ""
