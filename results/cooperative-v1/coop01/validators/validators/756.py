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

    def tokenize(line: str):
        for ch in line:
            if ch not in " \t+-" and not ("0" <= ch <= "9"):
                return None
        return line.split()

    def parse_integer(token: str):
        if not token:
            return None
        i = 0
        sign = 1
        if token[0] in "+-":
            sign = -1 if token[0] == "-" else 1
            i = 1
        if i == len(token):
            return None
        value = 0
        for ch in token[i:]:
            if not ("0" <= ch <= "9"):
                return None
            value = min(1000, value * 10 + ord(ch) - ord("0"))
        return sign * value

    first = tokenize(lines[0])
    if first is None or len(first) != 1:
        return False, "format: first line must contain one integer"
    n = parse_integer(first[0])
    if n is None:
        return False, "format: invalid integer"
    if not 1 <= n <= 90:
        return False, "range: n must be between 1 and 90"

    second = tokenize(lines[1])
    if second is None:
        return False, "format: invalid character on second line"
    if len(second) != n:
        return False, "count: expected exactly n minute values"

    previous = 0
    for token in second:
        value = parse_integer(token)
        if value is None:
            return False, "format: invalid minute integer"
        if not 1 <= value <= 90:
            return False, "range: minute values must be between 1 and 90"
        if value <= previous:
            return False, "order: minute values must be strictly increasing"
        previous = value

    return True, ""
