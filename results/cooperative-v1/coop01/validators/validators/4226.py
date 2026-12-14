def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*(?:\r?\n)?", input_text)
    if match is None:
        return False, "format: expected two integers on one line"

    x, y = map(int, match.groups())
    if not 1 <= x <= 100 or not 1 <= y <= 100:
        return False, "range: X and Y must be between 1 and 100"
    return True, ""
