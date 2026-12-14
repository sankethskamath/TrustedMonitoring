def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if not text or "\n" in text or "\r" in text:
        return False, "format: expected one line containing one integer"
    if any(ch < "0" or ch > "9" for ch in text):
        return False, "format: expected an ASCII decimal integer"

    value = text.lstrip("0")
    if not value:
        return False, "range: n must be at least 1"

    upper = "1" + "0" * 100000
    if len(value) > len(upper) or (len(value) == len(upper) and value > upper):
        return False, "range: n must be at most 10^100000"

    return True, ""
