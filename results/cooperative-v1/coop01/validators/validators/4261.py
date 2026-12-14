import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    match = re.fullmatch(
        r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]+([0-9]+)[ \t]*(?:\r?\n)?",
        input_text,
    )
    if match is None:
        return False, "format: expected A B C on one line"

    values = []
    for token in match.groups():
        if len(token) > 2:
            return False, "range: values must be between 1 and 20"
        values.append(int(token))

    a, b, c = values
    if not (1 <= a <= 20 and 1 <= b <= 20 and 1 <= c <= 20):
        return False, "range: values must be between 1 and 20"
    if b > a:
        return False, "promise: B must not exceed A"

    return True, ""
