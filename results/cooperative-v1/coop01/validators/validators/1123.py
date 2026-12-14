import re

def validate(input_text: str) -> tuple[bool, str]:
    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*(?:\r?\n)?",
        input_text,
    )
    if match is None:
        return False, "format: expected exactly two integers on one line"

    n, k = map(int, match.groups())
    if not 2 <= n <= 10**5:
        return False, "range: N must be between 2 and 100000"
    if not 1 <= k <= 10**5:
        return False, "range: K must be between 1 and 100000"
    return True, ""
