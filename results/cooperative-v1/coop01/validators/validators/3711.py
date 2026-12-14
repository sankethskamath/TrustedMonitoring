import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*(?:\r?\n)?",
        input_text,
    )
    if match is None:
        return False, "format: expected exactly three integers on one line"

    n, m, k = map(int, match.groups())
    if not (1 <= n <= 10**9 and 1 <= m <= 10**9 and 1 <= k <= 2 * 10**9):
        return False, "range: n and m must be in [1, 10^9], and k in [1, 2·10^9]"

    return True, ""
