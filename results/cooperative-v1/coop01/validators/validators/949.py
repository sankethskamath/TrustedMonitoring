def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one line"

    import re

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", text, flags=re.ASCII)
    if match is None:
        return False, "format: expected two ASCII integers on one line"

    a, b = map(int, match.groups())
    limit = 10**100
    if a < 1 or b < 1 or a > limit or b > limit:
        return False, "range: integers must be between 1 and 10^100"
    if a > b:
        return False, "order: a must be less than or equal to b"

    return True, ""
