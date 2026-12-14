def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if any(ch not in "0123456789 \t\n" for ch in text):
        return False, "format: invalid character"

    if text.endswith("\n"):
        text = text[:-1]
    lines = text.split("\n")
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    first = lines[0].split()
    if len(first) != 1:
        return False, "format: first line must contain one integer"
    n = int(first[0])
    if not 2 <= n <= 10**5:
        return False, "range: n must be between 2 and 100000"

    values = lines[1].split()
    if len(values) != n:
        return False, "count: expected n array elements"
    for token in values:
        value = int(token)
        if not 1 <= value <= 10**9:
            return False, "range: array elements must be between 1 and 1000000000"

    return True, ""
