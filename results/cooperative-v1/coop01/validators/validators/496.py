def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]
    if "\n" in text:
        return False, "format: expected exactly one line"

    import re
    if re.fullmatch(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+){3}[ \t]*", text) is None:
        return False, "format: expected exactly four integers"

    for token in text.split():
        digits = token.lstrip("+-").lstrip("0") or "0"
        if len(digits) > 4:
            return False, "range: each integer must be between 1 and 1000"
        value = int(digits)
        if token.startswith("-"):
            value = -value
        if not 1 <= value <= 1000:
            return False, "range: each integer must be between 1 and 1000"

    return True, ""
