import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*(?:\r?\n)?", input_text)
    if match is None:
        return False, "format: expected two integers on one line"

    l, r = map(int, match.groups())
    if l < 1 or r > 10**18:
        return False, "range: l and r must be from 1 to 10^18"
    if l > r:
        return False, "order: l must not exceed r"

    return True, ""
