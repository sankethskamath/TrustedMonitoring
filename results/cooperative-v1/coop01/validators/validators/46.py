def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    if input_text.endswith("\r\n"):
        line = input_text[:-2]
    elif input_text.endswith("\n"):
        line = input_text[:-1]
    else:
        line = input_text

    import re

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", line)
    if match is None:
        return False, "format: expected two integers on one line"

    for token in match.groups():
        normalized = token.lstrip("0") or "0"
        if normalized == "0" or len(normalized) > 7 or (
            len(normalized) == 7 and normalized > "1000000"
        ):
            return False, "range: n and m must be between 1 and 1000000"

    return True, ""
