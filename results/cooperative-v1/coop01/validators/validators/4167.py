import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    match = re.fullmatch(
        r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*(?:\r?\n)?",
        input_text,
    )
    if match is None:
        return False, "format: expected N K on one line"

    values = []
    for token in match.groups():
        significant = token.lstrip("0")
        if not significant:
            values.append(0)
        elif len(significant) > 6:
            return False, "range: N and K must be between 1 and 200000"
        else:
            values.append(int(significant))

    if any(value < 1 or value > 200000 for value in values):
        return False, "range: N and K must be between 1 and 200000"

    return True, ""
