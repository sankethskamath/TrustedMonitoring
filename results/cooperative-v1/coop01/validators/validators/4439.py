def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    values = []
    for line in lines:
        token = line.strip(" \t")
        if not token or any(ch < "0" or ch > "9" for ch in token):
            return False, "format: each line must contain one ASCII integer"
        values.append(int(token))

    if any(value not in (1, 2, 3) for value in values):
        return False, "range: A and B must be between 1 and 3"
    if values[0] == values[1]:
        return False, "distinctness: A and B must differ"

    return True, ""
