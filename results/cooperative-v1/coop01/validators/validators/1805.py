def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if not lines:
        return False, "format: missing query count"

    def parse_integer(line: str):
        i = 0
        while i < len(line) and line[i] in " \t":
            i += 1
        start = i
        while i < len(line) and "0" <= line[i] <= "9":
            i += 1
        if i == start:
            return None
        value = int(line[start:i])
        while i < len(line) and line[i] in " \t":
            i += 1
        if i != len(line):
            return None
        return value

    q = parse_integer(lines[0])
    if q is None:
        return False, "format: invalid query count"
    if not 1 <= q <= 100:
        return False, "range: query count must be between 1 and 100"
    if len(lines) != q + 1:
        return False, "count: expected exactly one line per query"

    for index, line in enumerate(lines[1:], 1):
        n = parse_integer(line)
        if n is None:
            return False, f"format: invalid integer on query line {index + 1}"
        if not 2 <= n <= 10**9:
            return False, f"range: n on query line {index + 1} must be between 2 and 10^9"

    return True, ""
