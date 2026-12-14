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

    s, t = lines
    if any(ch not in "01" for ch in s):
        return False, "alphabet: s must contain only 0 and 1"
    if not 2 <= len(s) <= 100_000:
        return False, "range: |s| must be between 2 and 100000"
    if "0" not in s or "1" not in s:
        return False, "promise: s must contain both 0 and 1"

    if any(ch < "a" or ch > "z" for ch in t):
        return False, "alphabet: t must contain only lowercase English letters"
    if not 1 <= len(t) <= 1_000_000:
        return False, "range: |t| must be between 1 and 1000000"

    return True, ""
