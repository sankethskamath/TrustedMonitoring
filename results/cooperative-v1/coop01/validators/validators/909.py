def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: expected text input"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 3:
        return False, "count: expected exactly three lines"

    for line in lines:
        field = line.strip(" \t")
        if not field or any(ch < "0" or ch > "9" for ch in field):
            return False, "format: each line must contain one integer"

        value = field.lstrip("0") or "0"
        if len(value) > 2 or value == "0" or int(value) > 10:
            return False, "range: each integer must be between 1 and 10"

    return True, ""
