def validate(input_text: str) -> tuple[bool, str]:
    import re

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]
    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one input line"

    match = re.fullmatch(r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*", text)
    if match is None:
        return False, "format: expected two integers on one line"

    s, p = map(int, match.groups())
    if not (1 <= s <= 10**12 and 1 <= p <= 10**12):
        return False, "range: S and P must be between 1 and 10^12"

    return True, ""
