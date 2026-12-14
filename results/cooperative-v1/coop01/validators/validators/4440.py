def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str) or re.fullmatch(r"[0-9]+(?:\r?\n)?", input_text) is None:
        return False, "format: expected one ASCII integer on a single line"
    value = int(input_text.rstrip("\r\n"))
    if not 1 <= value <= 1000:
        return False, "range: L must be between 1 and 1000"
    return True, ""
