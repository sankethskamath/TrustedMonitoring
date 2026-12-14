import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]*(?:\r?\n)?", input_text)
    if match is None:
        return False, "format: expected a single line containing one integer"

    p = int(match.group(1))
    if not 2 <= p < 2000:
        return False, "range: p must satisfy 2 <= p < 2000"

    for d in range(2, int(p**0.5) + 1):
        if p % d == 0:
            return False, "promise: p must be prime"

    return True, ""
