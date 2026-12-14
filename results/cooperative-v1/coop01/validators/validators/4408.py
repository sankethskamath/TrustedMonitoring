def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    lines = input_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 4:
        return False, "format: expected exactly four input lines"

    parsed_lines = []
    for line in lines:
        if line.endswith("\r"):
            line = line[:-1]
        if "\r" in line:
            return False, "format: invalid line ending"
        stripped = line.strip(" \t")
        if not stripped:
            return False, "format: empty input line"
        tokens = stripped.split()
        values = []
        for token in tokens:
            if not token or any(ch not in "0123456789+-" for ch in token):
                return False, "format: invalid integer"
            digits = token[1:] if token[:1] in "+-" else token
            if not digits or any(ch not in "0123456789" for ch in digits):
                return False, "format: invalid integer"
            try:
                values.append(int(token, 10))
            except ValueError:
                return False, "format: invalid integer"
        parsed_lines.append(values)

    if len(parsed_lines[0]) != 2:
        return False, "count: first line must contain two integers"
    n, k = parsed_lines[0]
    if not (1 <= n <= 500 and 1 <= k <= 10):
        return False, "range: n or k is outside its allowed range"

    if len(parsed_lines[1]) != n * k:
        return False, "count: incorrect number of card values"
    if len(parsed_lines[2]) != n:
        return False, "count: incorrect number of favorite values"
    if len(parsed_lines[3]) != k:
        return False, "count: incorrect number of joy values"

    for value in parsed_lines[1]:
        if not 1 <= value <= 100000:
            return False, "range: card value is outside its allowed range"
    for value in parsed_lines[2]:
        if not 1 <= value <= 100000:
            return False, "range: favorite value is outside its allowed range"
    joys = parsed_lines[3]
    for value in joys:
        if not 1 <= value <= 100000:
            return False, "range: joy value is outside its allowed range"
    for i in range(1, k):
        if joys[i - 1] >= joys[i]:
            return False, "order: joy values must be strictly increasing"

    return True, ""
