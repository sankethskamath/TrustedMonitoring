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

    def parse_bounded(token: str, limit: int):
        if not token:
            return None
        negative = token[0] == "-"
        digits = token[1:] if negative else token
        if not digits or any(ch < "0" or ch > "9" for ch in digits):
            return None
        value = 0
        for ch in digits:
            value = value * 10 + ord(ch) - 48
            if value > limit:
                return None
        return -value if negative else value

    n = parse_bounded(lines[0], 200000)
    if n is None or not 1 <= n <= 200000:
        return False, "range: n must be between 1 and 200000"

    fields = lines[1].split(" ")
    if len(fields) != n or any(not field for field in fields):
        return False, "count: expected n integers separated by single spaces"

    has_zero = False
    for field in fields:
        value = parse_bounded(field, 1000000000)
        if value is None:
            return False, "format: array elements must be integers in range"
        has_zero |= value == 0

    if not has_zero:
        return False, "promise: the array must contain at least one zero"
    return True, ""
