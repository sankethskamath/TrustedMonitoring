import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one input line"

    match = re.fullmatch(r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*", text)
    if match is None:
        return False, "format: expected two integers on one line"

    n, m = map(int, match.groups())
    if not 1 <= n <= 10**5:
        return False, "range: N must be between 1 and 100000"
    if not n <= m <= 10**9:
        return False, "range: M must be between N and 1000000000"

    return True, ""
