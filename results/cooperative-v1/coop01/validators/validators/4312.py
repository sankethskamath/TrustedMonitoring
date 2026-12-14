import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    pattern = r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]+([0-9]+)[ \t]+([0-9]+)[ \t]*(?:\r\n|\n)?"
    match = re.fullmatch(pattern, input_text)
    if match is None:
        return False, "format: expected four ASCII integers on one line"

    if any(not 1 <= int(value) <= 100 for value in match.groups()):
        return False, "range: each value must be between 1 and 100"

    return True, ""
