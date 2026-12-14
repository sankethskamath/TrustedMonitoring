import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]*(?:\r?\n)?", input_text)
    if match is None:
        return False, "format: expected one integer on a single line"

    digits = match.group(1).lstrip("0")
    if not digits or len(digits) > 15 or (len(digits) == 15 and digits > "999999999999999"):
        return False, "range: n must satisfy 1 <= n < 10^15"

    return True, ""
