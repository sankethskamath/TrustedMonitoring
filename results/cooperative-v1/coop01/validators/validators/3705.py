def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    n_text = lines[0].strip(" \t")
    if not n_text or any(ch < "0" or ch > "9" for ch in n_text):
        return False, "format: first line must contain an ASCII integer"

    n = int(n_text)
    if not 1 <= n <= 100:
        return False, "range: n must be between 1 and 100"

    digits = lines[1]
    if len(digits) != n:
        return False, "count: digit string length must equal n"
    if any(ch < "0" or ch > "9" for ch in digits):
        return False, "alphabet: digit string must contain only ASCII digits"

    return True, ""
