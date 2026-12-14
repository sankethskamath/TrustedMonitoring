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

    def tokens_on_line(line: str):
        if any(ch not in "0123456789 \t" for ch in line):
            return None
        return line.split()

    first = tokens_on_line(lines[0])
    second = tokens_on_line(lines[1])
    if first is None or second is None:
        return False, "format: invalid character"
    if len(first) != 1:
        return False, "format: expected one integer on the first line"

    def bounded_integer(token: str, maximum: int):
        value = 0
        for ch in token:
            value = value * 10 + ord(ch) - ord("0")
            if value > maximum:
                return None
        return value

    n = bounded_integer(first[0], 1000)
    if n is None or n < 1:
        return False, "range: n must be between 1 and 1000"
    if len(second) != n:
        return False, "count: expected n banknote values"

    values = []
    for token in second:
        value = bounded_integer(token, 1_000_000)
        if value is None or value < 1:
            return False, "range: banknote values must be between 1 and 1000000"
        values.append(value)

    if len(set(values)) != n:
        return False, "distinctness: banknote values must be distinct"

    return True, ""
