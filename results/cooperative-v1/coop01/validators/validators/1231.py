import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: expected text input"

    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*(?:\r?\n)?",
        input_text,
    )
    if match is None:
        return False, "format: expected two integers on one line"

    for token in match.groups():
        negative = token.startswith("-")
        digits = token[1:] if token[:1] in "+-" else token
        normalized = digits.lstrip("0") or "0"
        if negative and normalized != "0":
            return False, "range: values must be between 0 and 100"
        if len(normalized) > 3 or (len(normalized) == 3 and normalized > "100"):
            return False, "range: values must be between 0 and 100"

    return True, ""
