def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    match = re.fullmatch(
        r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*(?:\r?\n)?",
        input_text,
    )
    if match is None:
        return False, "format: expected two integers on one line"

    for value in match.groups():
        normalized = value.lstrip("0") or "0"
        if len(normalized) > 19 or (
            len(normalized) == 19 and normalized > "1000000000000000000"
        ) or normalized == "0":
            return False, "range: n and m must be between 1 and 10^18"

    return True, ""
