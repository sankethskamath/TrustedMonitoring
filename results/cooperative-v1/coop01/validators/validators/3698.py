def validate(input_text: str) -> tuple[bool, str]:
    try:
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

        n, k = lines
        if not n or any(ch not in "01" for ch in n):
            return False, "alphabet: n must contain only binary digits"
        if n[0] != "1":
            return False, "format: n must have no leading zeros"
        if len(n) > 1000:
            return False, "range: n must be less than 2^1000"

        if not k or any(ch < "0" or ch > "9" for ch in k):
            return False, "format: k must be a nonnegative decimal integer"
        if int(k) > 1000:
            return False, "range: k must be between 0 and 1000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
