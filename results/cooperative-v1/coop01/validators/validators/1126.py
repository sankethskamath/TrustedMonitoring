import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*",
        text,
    )
    if match is None:
        return False, "format: expected N X M on one line"

    n, x, m = (int(token) for token in match.groups())
    if not 1 <= n <= 10**10:
        return False, "range: N must be between 1 and 10^10"
    if not 0 <= x < m <= 10**5:
        return False, "range: require 0 <= X < M <= 10^5"

    return True, ""
