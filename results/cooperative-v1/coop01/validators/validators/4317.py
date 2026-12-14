import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*(?:\r?\n)?",
        input_text,
    )
    if match is None:
        return False, "format: expected two integers on one line"

    try:
        a = int(match.group(1))
        b = int(match.group(2))
    except ValueError:
        return False, "range: integer is outside the supported range"

    if not (-100 <= a <= 100 and -100 <= b <= 100):
        return False, "range: A and B must be between -100 and 100"

    return True, ""
