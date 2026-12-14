def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]*(?:\r?\n)?", input_text)
    if match is None:
        return False, "format: expected one ASCII integer on a single line"

    n = int(match.group(1))
    if not 1 <= n <= 10**9:
        return False, "range: n must be between 1 and 1000000000"

    return True, ""
