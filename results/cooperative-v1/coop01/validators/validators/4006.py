def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: expected text input"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected one input line"

    token = text.strip(" \t")
    if not token or any(ch < "0" or ch > "9" for ch in token):
        return False, "format: expected one ASCII integer"

    value = token.lstrip("0") or "0"
    if value == "0" or len(value) > 10 or (len(value) == 10 and value > "1000000000"):
        return False, "range: n must be from 1 to 1000000000"

    return True, ""
