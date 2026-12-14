def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    if text.count("\n") != 1:
        return False, "format: expected exactly two lines"

    first, second = text.split("\n")
    if not first or any(ch < "0" or ch > "9" for ch in first):
        return False, "format: invalid n"

    n = int(first)
    if not 1 <= n <= 100000:
        return False, "range: n must be between 1 and 100000"

    if not second:
        return False, "count: missing sequence"
    values = second.split(" ")
    if len(values) != n:
        return False, "count: expected n sequence values"
    for value in values:
        if not value or any(ch < "0" or ch > "9" for ch in value):
            return False, "format: invalid sequence value"
        if not 1 <= int(value) <= 10**9:
            return False, "range: sequence values must be between 1 and 1000000000"

    return True, ""
