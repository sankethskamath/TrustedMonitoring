def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    # Accept LF or CRLF line endings, but not bare carriage returns.
    if "\r" in input_text:
        for i, ch in enumerate(input_text):
            if ch == "\r" and (i + 1 == len(input_text) or input_text[i + 1] != "\n"):
                return False, "format: invalid line ending"
        input_text = input_text.replace("\r\n", "\n")

    if input_text.endswith("\n"):
        input_text = input_text[:-1]
    if "\n" in input_text:
        return False, "format: expected exactly one line"

    import re
    match = re.fullmatch(r"[ \t]*([+-]?[0-9]+)[ \t]*", input_text)
    if match is None:
        return False, "format: expected one ASCII integer"

    token = match.group(1)
    negative = token.startswith("-")
    digits = token[1:] if token[:1] in "+-" else token
    digits = digits.lstrip("0") or "0"

    # The only legal values have at most five significant digits.
    if len(digits) > 5:
        return False, "range: n must be between 1 and 10000"
    value = int(digits)
    if negative:
        value = -value
    if not 1 <= value <= 10000:
        return False, "range: n must be between 1 and 10000"

    return True, ""
