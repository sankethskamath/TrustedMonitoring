def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: expected text input"

    text = input_text
    if "\n" in text:
        if not text.endswith("\n") or text.count("\n") != 1:
            return False, "format: expected a single line"
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]
    if "\r" in text:
        return False, "format: unexpected carriage return"

    line = text.strip(" \t")
    if not line:
        return False, "format: expected five integers"
    tokens = line.split()
    if len(tokens) != 5:
        return False, "count: expected five integers"

    values = []
    for token in tokens:
        if not token or token.lstrip("+-").isdigit() is False or any(ch < "0" or ch > "9" for ch in token.lstrip("+-")):
            return False, "format: expected ASCII integers"
        if token in ("+", "-"):
            return False, "format: expected ASCII integers"
        values.append(int(token))

    if any(value < 0 or value > 100 for value in values):
        return False, "range: each integer must be between 0 and 100"
    return True, ""
