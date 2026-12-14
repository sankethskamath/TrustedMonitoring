def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one line"

    field = text.strip(" \t")
    if not field:
        return False, "format: missing integer"
    if any(ch < "0" or ch > "9" for ch in field):
        return False, "format: expected one ASCII integer"

    digits = field.lstrip("0") or "0"
    if len(digits) > 7:
        return False, "range: n must be between 3 and 1000000"
    n = int(digits)
    if not 3 <= n <= 1_000_000:
        return False, "range: n must be between 3 and 1000000"

    return True, ""
