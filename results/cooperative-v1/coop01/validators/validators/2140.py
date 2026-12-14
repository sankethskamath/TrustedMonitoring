def validate(input_text: str) -> tuple[bool, str]:
    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 3:
        return False, "format: expected exactly three lines"

    s = lines[0]
    if not 2 <= len(s) <= 200_000:
        return False, "range: string length must be from 2 to 200000"
    if any(not ("a" <= c <= "z") for c in s):
        return False, "alphabet: string must contain lowercase Latin letters"

    def tokens(line: str) -> list[str]:
        result = []
        start = None
        for i, c in enumerate(line):
            if c in " \t":
                if start is not None:
                    result.append(line[start:i])
                    start = None
            elif start is None:
                start = i
        if start is not None:
            result.append(line[start:])
        return result

    def parse_integer(token: str) -> tuple[bool, int | None]:
        if not token:
            return False, None
        i = 0
        negative = False
        if token[0] in "+-":
            negative = token[0] == "-"
            i = 1
        if i == len(token):
            return False, None
        for c in token[i:]:
            if not ("0" <= c <= "9"):
                return False, None
        digits = token[i:].lstrip("0")
        if not digits:
            return True, 0
        if len(digits) > 6:
            return True, None
        value = int(digits)
        return True, -value if negative else value

    m_tokens = tokens(lines[1])
    if len(m_tokens) != 1:
        return False, "format: second line must contain one integer"
    ok, m = parse_integer(m_tokens[0])
    if not ok:
        return False, "format: invalid integer for m"
    if m is None or not 1 <= m <= 100_000:
        return False, "range: m must be from 1 to 100000"

    a_tokens = tokens(lines[2])
    if len(a_tokens) != m:
        return False, "count: third line must contain exactly m integers"
    for token in a_tokens:
        ok, a = parse_integer(token)
        if not ok:
            return False, "format: invalid integer in the third line"
        if a is None or a < 1 or 2 * a > len(s):
            return False, "range: each a_i must satisfy 1 <= a_i and 2*a_i <= len(s)"

    return True, ""
