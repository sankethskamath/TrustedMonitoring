import re


def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"
    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]*(?:\r?\n)?", input_text)
    if match is None:
        return False, "format: expected one integer on one line"
    k = int(match.group(1))
    if not 1 <= k <= 100000:
        return False, "range: K must be between 1 and 100000"
    return True, ""
