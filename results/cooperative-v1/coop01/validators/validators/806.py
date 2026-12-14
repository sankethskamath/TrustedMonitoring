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

    text = text.strip(" \t")
    if not text:
        return False, "format: missing input line"

    tokens = []
    start = 0
    for i, ch in enumerate(text):
        if ch in " \t":
            if start < i:
                tokens.append(text[start:i])
            start = i + 1
    if start < len(text):
        tokens.append(text[start:])

    if len(tokens) != 3:
        return False, "format: expected exactly three integers"

    values = []
    for token in tokens:
        digits = token
        negative = False
        if digits[:1] in ("+", "-"):
            negative = digits[0] == "-"
            digits = digits[1:]
        if not digits or any(ch < "0" or ch > "9" for ch in digits):
            return False, "format: expected ASCII integers"

        significant = digits.lstrip("0")
        if len(significant) > 10:
            return False, "range: integer outside allowed bounds"
        value = int(significant or "0")
        if negative:
            value = -value
        values.append(value)

    n, l, r = values
    if not 1 <= n <= 200000:
        return False, "range: n must be between 1 and 200000"
    if not 1 <= l <= r <= 10**9:
        return False, "range: require 1 <= l <= r <= 1000000000"

    return True, ""
