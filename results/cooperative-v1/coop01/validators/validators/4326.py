def validate(input_text: str) -> tuple[bool, str]:
    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one input line"

    field = text.strip(" \t")
    if not field:
        return False, "format: missing integer N"

    digits = field
    if digits[0] in "+-":
        digits = digits[1:]
    if not digits or any(ch < "0" or ch > "9" for ch in digits):
        return False, "format: expected one ASCII integer"

    n = int(field)
    if not 1 <= n <= 1000:
        return False, "range: N must be between 1 and 1000"

    return True, ""
