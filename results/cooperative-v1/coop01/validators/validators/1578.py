import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: expected text input"

    match = re.fullmatch(r"[ \t]*([+-]?([0-9]+))[ \t]*(?:\r?\n)?", input_text)
    if match is None:
        return False, "format: expected one integer on one line"

    token = match.group(1)
    digits = match.group(2).lstrip("0") or "0"
    if token.startswith("-") or digits == "0" or len(digits) > 10 or (
        len(digits) == 10 and digits > "1000000000"
    ):
        return False, "range: N must be between 1 and 1000000000"

    return True, ""
