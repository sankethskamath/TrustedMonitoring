import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    match = re.fullmatch(r"([0-9]+)(?:\r?\n)?", input_text)
    if match is None:
        return False, "format: expected one integer on one line"

    n = int(match.group(1))
    if not 1 <= n <= 100:
        return False, "range: n must be between 1 and 100"

    return True, ""
