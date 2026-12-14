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

    n_text, colors = lines
    if not n_text or any(ch < "0" or ch > "9" for ch in n_text):
        return False, "format: N must be an ASCII integer"

    n_digits = n_text.lstrip("0") or "0"
    if len(n_digits) > 6 or (len(n_digits) == 6 and n_digits > "200000"):
        return False, "range: N must be between 2 and 200000"
    n = int(n_digits)
    if n < 2:
        return False, "range: N must be between 2 and 200000"

    if any(ch not in "RW" for ch in colors):
        return False, "alphabet: colors must contain only R or W"
    if len(colors) != n:
        return False, "count: number of colors must equal N"

    return True, ""
