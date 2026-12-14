def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    import re

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", text)
    if match is None:
        return False, "format: expected two integers on one line"

    x, y = map(int, match.groups())
    if not (0 <= x <= 10**9 and 0 <= y <= 10**9):
        return False, "range: integers must be between 0 and 1000000000"

    return True, ""
