def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    def tokens(line: str):
        if not line or any(c not in "0123456789 \t" for c in line):
            return None
        result = line.split()
        return result if result else None

    if not lines:
        return False, "format: missing query count"

    first = tokens(lines[0])
    if first is None:
        return False, "format: invalid query count line"
    if len(first) != 1:
        return False, "count: expected one query count"
    q = int(first[0])
    if not 1 <= q <= 200:
        return False, "range: query count must be between 1 and 200"
    if len(lines) != 1 + 2 * q:
        return False, "count: expected exactly two lines per query"

    for case in range(q):
        n_line = tokens(lines[1 + 2 * case])
        if n_line is None:
            return False, "format: invalid n line"
        if len(n_line) != 1:
            return False, "count: expected one n value"
        n = int(n_line[0])
        if not 1 <= n <= 200:
            return False, "range: n must be between 1 and 200"

        p_tokens = tokens(lines[2 + 2 * case])
        if p_tokens is None:
            return False, "format: invalid permutation line"
        if len(p_tokens) != n:
            return False, "count: permutation must contain exactly n values"

        seen = set()
        for token in p_tokens:
            value = int(token)
            if not 1 <= value <= n:
                return False, "range: permutation value is outside 1..n"
            if value in seen:
                return False, "distinctness: permutation values must be distinct"
            seen.add(value)

    return True, ""
