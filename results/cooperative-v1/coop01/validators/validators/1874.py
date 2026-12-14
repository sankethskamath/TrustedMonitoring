def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one input line"

    tokens = []
    current = []
    for ch in text:
        if ch in " \t":
            if current:
                tokens.append("".join(current))
                current = []
        else:
            current.append(ch)
    if current:
        tokens.append("".join(current))

    if len(tokens) != 3:
        return False, "count: expected exactly three integers"

    values = []
    for token in tokens:
        digits = token
        if digits[:1] in ("+", "-"):
            digits = digits[1:]
        if not digits or any(ch < "0" or ch > "9" for ch in digits):
            return False, "format: expected ASCII integers"
        values.append(int(token))

    if any(value < 1 or value > 1000 for value in values):
        return False, "range: edge lengths must be between 1 and 1000"

    return True, ""
