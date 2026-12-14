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

    def tokens_on_line(line):
        for ch in line:
            if ch not in " \t+-" and not ("0" <= ch <= "9"):
                return None
        return [token for token in line.replace("\t", " ").split(" ") if token]

    def parse_integer(token, cap):
        i = 0
        sign = 1
        if token and token[0] in "+-":
            if token[0] == "-":
                sign = -1
            i = 1
        if i == len(token):
            return None
        magnitude = 0
        for ch in token[i:]:
            if not ("0" <= ch <= "9"):
                return None
            magnitude = min(cap + 1, magnitude * 10 + ord(ch) - ord("0"))
        return sign, magnitude

    first = tokens_on_line(lines[0])
    if first is None:
        return False, "alphabet: invalid character on first line"
    if len(first) != 1:
        return False, "format: first line must contain one integer"
    parsed_n = parse_integer(first[0], 300000)
    if parsed_n is None:
        return False, "format: invalid integer on first line"
    sign, n = parsed_n
    if sign < 0 or not 1 <= n <= 300000:
        return False, "range: n must be between 1 and 300000"

    second = tokens_on_line(lines[1])
    if second is None:
        return False, "alphabet: invalid character on second line"
    if len(second) != n:
        return False, "count: second line must contain exactly n integers"

    for token in second:
        parsed = parse_integer(token, 10**9)
        if parsed is None:
            return False, "format: invalid integer on second line"
        _, magnitude = parsed
        if magnitude > 10**9:
            return False, "range: each a_i must be between -1000000000 and 1000000000"

    return True, ""
