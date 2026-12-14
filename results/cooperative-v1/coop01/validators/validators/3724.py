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

    n_text, s = lines
    if not n_text or any(ch not in "0123456789" for ch in n_text):
        return False, "format: N must be an ASCII integer"

    significant = n_text.lstrip("0")
    if not significant or len(significant) > 7:
        return False, "range: N must be between 1 and 1000000"
    n = int(significant)
    if not 1 <= n <= 1_000_000:
        return False, "range: N must be between 1 and 1000000"

    if any(ch not in "ABC" for ch in s):
        return False, "alphabet: S must contain only A, B, and C"
    if len(s) != n:
        return False, "count: S must have length N"

    return True, ""
