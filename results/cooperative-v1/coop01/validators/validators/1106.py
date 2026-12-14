def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    lines = input_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    cleaned = []
    for line in lines:
        if line.endswith("\r"):
            line = line[:-1]
        if any(ch not in " \t0123456789" for ch in line):
            return False, "format: lines must contain only ASCII integers and spaces"
        tokens = line.split()
        if not tokens or any(not token.isascii() or not token.isdigit() for token in tokens):
            return False, "format: expected ASCII decimal integers"
        cleaned.append(tokens)

    if len(cleaned[0]) != 1:
        return False, "format: first line must contain one integer"

    n = int(cleaned[0][0])
    if not 1 <= n <= 10:
        return False, "range: n must be between 1 and 10"

    expected = 2 ** (n + 1) - 2
    values = cleaned[1]
    if len(values) != expected:
        return False, "count: expected exactly 2^(n+1)-2 light counts"

    for token in values:
        value = int(token)
        if not 1 <= value <= 100:
            return False, "range: light counts must be between 1 and 100"

    return True, ""
