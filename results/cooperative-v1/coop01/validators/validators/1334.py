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

    header = lines[0]
    if any(ch not in "0123456789+- \t" for ch in header):
        return False, "format: invalid first line"
    fields = header.strip(" \t").split()
    if len(fields) != 2:
        return False, "format: expected two integers"

    def parse_integer(token: str):
        if not token:
            return None
        digits = token
        sign = 1
        if digits[0] in "+-":
            if digits[0] == "-":
                sign = -1
            digits = digits[1:]
        if not digits or any(ch not in "0123456789" for ch in digits):
            return None
        digits = digits.lstrip("0") or "0"
        if len(digits) > 6:
            return sign * 1000000
        return sign * int(digits)

    n = parse_integer(fields[0])
    k = parse_integer(fields[1])
    if n is None or k is None:
        return False, "format: invalid integer"
    if not (1 <= n <= 100000 and 1 <= k <= 100000):
        return False, "range: n and k must be between 1 and 100000"

    s = lines[1]
    if any(ch < "a" or ch > "z" for ch in s):
        return False, "alphabet: s must contain lowercase English letters"
    if len(s) != n:
        return False, "count: s length does not equal n"

    if k <= n:
        greatest = max(s)
        if all(ch == greatest for ch in s[:k]):
            return False, "promise: no valid string t exists"

    return True, ""
