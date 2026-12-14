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

    def parse_line(line):
        tokens = []
        i = 0
        length = len(line)
        while i < length:
            while i < length and line[i] in " \t":
                i += 1
            if i == length:
                break
            start = i
            while i < length and line[i] not in " \t":
                i += 1
            token = line[start:i]

            j = 0
            sign = 1
            if token[j] in "+-":
                if token[j] == "-":
                    sign = -1
                j += 1
            if j == len(token):
                return None

            value = 0
            for ch in token[j:]:
                if ch < "0" or ch > "9":
                    return None
                value = min(100001, value * 10 + ord(ch) - ord("0"))
            tokens.append(sign * value)
        return tokens

    first = parse_line(lines[0])
    if first is None or len(first) != 1:
        return False, "format: first line must contain one integer"
    n = first[0]
    if not 2 <= n <= 100000:
        return False, "range: n must be between 2 and 100000"

    values = parse_line(lines[1])
    if values is None:
        return False, "format: invalid integer list"
    if len(values) != n:
        return False, "count: expected n integers"

    seen = bytearray(n + 1)
    for value in values:
        if not 1 <= value <= n:
            return False, "range: permutation values must be between 1 and n"
        if seen[value]:
            return False, "distinctness: permutation values must be distinct"
        seen[value] = 1

    return True, ""
