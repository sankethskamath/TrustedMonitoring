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

    for line in lines:
        if not line or any(ch not in "0123456789 \t" for ch in line):
            return False, "format: invalid characters or empty line"

    first = lines[0].split()
    if len(first) != 1:
        return False, "format: first line must contain one integer"
    if any(ch not in "0123456789" for ch in first[0]):
        return False, "format: invalid integer"
    n = int(first[0])
    if not 2 <= n <= 50:
        return False, "range: N must be between 2 and 50"

    values = lines[1].split()
    if len(values) != n:
        return False, "count: expected N ingredient values"
    for token in values:
        if any(ch not in "0123456789" for ch in token):
            return False, "format: invalid integer"
        value = int(token)
        if not 1 <= value <= 1000:
            return False, "range: ingredient values must be between 1 and 1000"

    return True, ""
