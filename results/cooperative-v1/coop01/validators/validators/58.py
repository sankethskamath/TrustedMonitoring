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
        return False, "count: expected exactly three lines"

    values = []
    for line in lines:
        field = line.strip(" \t")
        if not field:
            return False, "format: expected one integer per line"
        digits = field[1:] if field[:1] in "+-" else field
        if not digits or any(ch < "0" or ch > "9" for ch in digits):
            return False, "format: expected one ASCII integer per line"
        values.append(int(field))

    n, a, b = values
    if not 1 <= n <= 1000:
        return False, "range: n must be between 1 and 1000"
    if not 1 <= a <= n:
        return False, "range: a must be between 1 and n"
    if not 1 <= b <= n:
        return False, "range: b must be between 1 and n"
    return True, ""
