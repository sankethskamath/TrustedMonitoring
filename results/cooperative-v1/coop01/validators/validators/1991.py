def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    integer_line = re.compile(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*")

    def parse_bounded(token: str, upper: int):
        digits = token.lstrip("0") or "0"
        limit = str(upper)
        if len(digits) > len(limit) or (len(digits) == len(limit) and digits > limit):
            return None
        return int(digits)

    if not lines or not integer_line.fullmatch(lines[0]):
        return False, "format: expected test case count"
    t = parse_bounded(lines[0].split()[0], 100)
    if t is None or t < 1:
        return False, "range: test case count must be in [1, 100]"
    if len(lines) != 1 + 2 * t:
        return False, "count: expected one length line and one permutation line per test case"

    total_n = 0
    for case in range(t):
        n_line = lines[1 + 2 * case]
        if not integer_line.fullmatch(n_line) or len(n_line.split()) != 1:
            return False, "format: expected one integer for permutation length"
        n = parse_bounded(n_line.split()[0], 200000)
        if n is None or n < 1:
            return False, "range: permutation length must be in [1, 200000]"
        total_n += n
        if total_n > 200000:
            return False, "range: sum of permutation lengths exceeds 200000"

        array_line = lines[2 + 2 * case]
        if not integer_line.fullmatch(array_line):
            return False, "format: expected a line of permutation integers"
        tokens = array_line.split()
        if len(tokens) != n:
            return False, "count: permutation must contain exactly n integers"

        seen = bytearray(n + 1)
        for token in tokens:
            value = parse_bounded(token, n)
            if value is None or value < 1:
                return False, "range: permutation values must be in [1, n]"
            if seen[value]:
                return False, "distinctness: permutation values must be distinct"
            seen[value] = 1

    return True, ""
