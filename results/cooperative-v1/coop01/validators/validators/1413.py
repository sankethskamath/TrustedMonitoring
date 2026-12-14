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

    n_text = n_text.lstrip("0") or "0"
    if len(n_text) > 5 or (len(n_text) == 5 and n_text > "65000"):
        return False, "range: n must be between 1 and 65000"
    n = int(n_text)
    if not 1 <= n <= 65000:
        return False, "range: n must be between 1 and 65000"

    if any(ch < "1" or ch > "9" for ch in s):
        return False, "alphabet: string must contain only digits 1 through 9"
    if len(s) != n:
        return False, "count: string length must equal n"

    return True, ""
