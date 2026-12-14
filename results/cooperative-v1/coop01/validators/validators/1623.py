import re

def validate(input_text: str) -> tuple[bool, str]:
    match = re.fullmatch(
        r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]+([0-9]+)[ \t]*(?:\r?\n)?",
        input_text,
    )
    if match is None:
        return False, "format: expected one line with exactly three integers"

    n, l, r = map(int, match.groups())
    if not (1 <= n <= 1000):
        return False, "range: n must be between 1 and 1000"
    if not (1 <= l <= r <= min(n, 20)):
        return False, "range: require 1 <= l <= r <= min(n, 20)"
    return True, ""
