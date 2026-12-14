def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "" and text.endswith("\n"):
        lines.pop()
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    s, k_text = lines
    if not 1 <= len(s) <= 1000:
        return False, "range: string length must be between 1 and 1000"
    if any(not ("a" <= ch <= "z") for ch in s):
        return False, "alphabet: string must contain only lowercase Latin letters"

    if not k_text:
        return False, "format: missing integer k"
    digits = k_text
    if digits[0] in "+-":
        digits = digits[1:]
    if not digits or any(ch < "0" or ch > "9" for ch in digits):
        return False, "format: k must be an ASCII integer"

    significant = digits.lstrip("0")
    if len(significant) > 2:
        return False, "range: k must be between 1 and 26"
    value = int(significant or "0")
    if k_text.startswith("-"):
        value = -value
    if not 1 <= value <= 26:
        return False, "range: k must be between 1 and 26"

    return True, ""
