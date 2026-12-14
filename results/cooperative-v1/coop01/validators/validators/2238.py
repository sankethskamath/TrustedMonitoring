def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one line"

    token = text.strip(" \t")
    if not token or any(ch < "0" or ch > "9" for ch in token):
        return False, "format: expected one ASCII integer"

    significant = token.lstrip("0")
    if not significant:
        return False, "range: n must be between 3 and 101"
    if len(significant) > 3:
        return False, "range: n must be between 3 and 101"

    n = int(significant)
    if n < 3 or n > 101:
        return False, "range: n must be between 3 and 101"
    if n % 2 == 0:
        return False, "range: n must be odd"

    return True, ""
