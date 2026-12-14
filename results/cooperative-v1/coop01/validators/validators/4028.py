def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if text.endswith("\n"):
        lines.pop()
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    n_text, s = lines
    if not n_text or any(ch < "0" or ch > "9" for ch in n_text):
        return False, "format: first line must be an ASCII integer"

    significant = n_text.lstrip("0") or "0"
    if len(significant) > 3 or not 1 <= int(significant) <= 100:
        return False, "range: n must be between 1 and 100"

    if not 1 <= len(s) <= 200:
        return False, "range: string length must be between 1 and 200"
    if any(ch not in "()" for ch in s):
        return False, "alphabet: string must contain only '(' and ')'"

    return True, ""
