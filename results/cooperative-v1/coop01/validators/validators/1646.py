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
    if not n_text or any(ch < "0" or ch > "9" for ch in n_text):
        return False, "format: first line must be an ASCII integer"

    n_digits = n_text.lstrip("0")
    n = int(n_digits) if len(n_digits) <= 3 and n_digits else 0
    if not 1 <= n <= 100:
        return False, "range: n must be between 1 and 100"

    if not s or any(ch not in "01" for ch in s):
        return False, "alphabet: string must be nonempty and contain only 0 and 1"
    if len(s) != n:
        return False, "count: string length must equal n"
    if len(s) > 1 and s[0] == "0":
        return False, "promise: string must have no redundant leading zeroes"

    return True, ""
