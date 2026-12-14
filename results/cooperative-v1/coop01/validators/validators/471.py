def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    def parse_integer(token):
        if not token:
            return None, "format"
        pos = 0
        negative = False
        if token[0] in "+-":
            negative = token[0] == "-"
            pos = 1
        digits = token[pos:]
        if not digits or any(ch < "0" or ch > "9" for ch in digits):
            return None, "format"
        significant = digits.lstrip("0") or "0"
        if len(significant) > 7:
            return None, "range"
        value = int(significant)
        if negative:
            value = -value
        return value, ""

    def tokenize(line):
        tokens = []
        current = []
        for ch in line:
            if ch in " \t\v\f":
                if current:
                    tokens.append("".join(current))
                    current = []
            else:
                current.append(ch)
        if current:
            tokens.append("".join(current))
        return tokens

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]
    lines = text.split("\n")
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    first = tokenize(lines[0])
    second = tokenize(lines[1])
    if len(first) != 2:
        return False, "count: first line must contain two integers"

    n, err = parse_integer(first[0])
    if err:
        return False, f"{err}: invalid n"
    if n < 1 or n > 100000:
        return False, "range: n must be between 1 and 100000"

    a, err = parse_integer(first[1])
    if err:
        return False, f"{err}: invalid starting coordinate"
    if a < -1000000 or a > 1000000:
        return False, "range: starting coordinate is out of bounds"

    if len(second) != n:
        return False, f"count: expected {n} checkpoint coordinates"
    for token in second:
        x, err = parse_integer(token)
        if err:
            return False, f"{err}: invalid checkpoint coordinate"
        if x < -1000000 or x > 1000000:
            return False, "range: checkpoint coordinate is out of bounds"

    return True, ""
