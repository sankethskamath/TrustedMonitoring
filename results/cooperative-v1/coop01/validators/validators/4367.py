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
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*",
        text,
    )
    if match is None:
        return False, "format: expected exactly two integers on one line"

    n, r = map(int, match.groups())
    if not 1 <= n <= 100:
        return False, "range: N must be between 1 and 100"
    if not 0 <= r <= 4111:
        return False, "range: R must be between 0 and 4111"
    return True, ""
