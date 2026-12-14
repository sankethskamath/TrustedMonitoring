import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one input line"

    fields = re.split(r"[ \t]+", text.strip(" \t"))
    if len(fields) != 3 or any(not re.fullmatch(r"[+-]?[0-9]+", field) for field in fields):
        return False, "format: expected three integers"

    a, b, c = map(int, fields)
    if any(value < -1000 or value > 1000 for value in (a, b, c)):
        return False, "range: coefficients must be between -1000 and 1000"
    if a == 0:
        return False, "promise: equation must be quadratic"
    if b * b - 4 * a * c <= 0:
        return False, "promise: equation must have two distinct real roots"

    return True, ""
