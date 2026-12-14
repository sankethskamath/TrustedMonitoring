def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    if not text or "\n" in text or "\r" in text:
        return False, "format: expected exactly one integer line"

    digits = text
    if digits[:1] in ("+", "-"):
        digits = digits[1:]
    if not digits or any(ch < "0" or ch > "9" for ch in digits):
        return False, "format: expected an ASCII integer"

    normalized = digits.lstrip("0") or "0"
    if text.startswith("-") and normalized != "0":
        return False, "range: N must be between 1 and 100"
    if len(normalized) > 3 or int(normalized) < 1 or int(normalized) > 100:
        return False, "range: N must be between 1 and 100"

    return True, ""
