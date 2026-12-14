def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    for line in lines:
        if any(ch not in " \t0123456789" for ch in line):
            return False, "format: expected ASCII integers separated by whitespace"

    first = lines[0].split()
    if len(first) != 1:
        return False, "format: first line must contain one integer"
    n = int(first[0])
    if not 1 <= n <= 500:
        return False, "range: n must be between 1 and 500"

    values = lines[1].split()
    if len(values) != n:
        return False, "count: expected exactly n array elements"
    for token in values:
        value = int(token)
        if not 1 <= value <= 10**18:
            return False, "range: array elements must be between 1 and 10^18"

    return True, ""
