def validate(input_text: str) -> tuple[bool, str]:
    import re

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one input line"

    match = re.fullmatch(r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*", text)
    if match is None:
        return False, "format: expected two integer fields"

    a, b = map(int, match.groups())
    if not (0 <= a <= 10**9 and 0 <= b <= 10**9):
        return False, "range: A and B must be between 0 and 10^9"
    if a == b:
        return False, "distinctness: A and B must differ"

    return True, ""
