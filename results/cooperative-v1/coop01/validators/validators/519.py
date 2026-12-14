def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 3:
        return False, "format: expected exactly three lines"

    values = []
    for line in lines:
        field = line.strip(" \t")
        if not field or any(ch < "0" or ch > "9" for ch in field):
            return False, "format: each line must contain one ASCII integer"
        values.append(int(field))

    l, p, q = values
    if not 1 <= l <= 1000:
        return False, "range: l must be between 1 and 1000"
    if not 1 <= p <= 500:
        return False, "range: p must be between 1 and 500"
    if not 1 <= q <= 500:
        return False, "range: q must be between 1 and 500"

    return True, ""
