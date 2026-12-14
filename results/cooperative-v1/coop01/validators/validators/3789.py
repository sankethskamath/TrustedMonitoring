def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    lines = input_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    normalized = []
    for line in lines:
        if "\r" in line:
            if line.endswith("\r") and line.count("\r") == 1:
                line = line[:-1]
            else:
                return False, "format: malformed line ending"
        normalized.append(line)

    tokens = [line.split() for line in normalized]
    if len(tokens[0]) != 1:
        return False, "format: first line must contain only N"

    def is_integer(token):
        if not token:
            return False
        if token[0] == "-":
            token = token[1:]
        return bool(token) and all("0" <= ch <= "9" for ch in token)

    n_token = tokens[0][0]
    if not is_integer(n_token) or n_token.startswith("-"):
        return False, "format: N must be a decimal integer"

    n = int(n_token)
    if not 1 <= n <= 100:
        return False, "range: N must be between 1 and 100"

    values = tokens[1]
    if len(values) != n:
        return False, "count: expected exactly N values"

    for token in values:
        if not is_integer(token):
            return False, "format: each value must be a decimal integer"
        if abs(int(token)) > 10**9:
            return False, "range: each value must have absolute value at most 10^9"

    return True, ""
