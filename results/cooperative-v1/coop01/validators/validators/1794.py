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
        if any(ch not in " \t+-0123456789" for ch in line):
            return None
        tokens = line.split()
        for token in tokens:
            digits = token[1:] if token[:1] in ("+", "-") else token
            if not digits or any(ch not in "0123456789" for ch in digits):
                return None
        return tokens

    first = tokens_on_line(lines[0])
    second = tokens_on_line(lines[1])
    if first is None or second is None:
        return False, "format: invalid integer or whitespace"
    if len(first) != 1:
        return False, "format: first line must contain one integer"

    try:
        n = int(first[0])
    except ValueError:
        return False, "range: n is outside the supported range"
    if not 2 <= n <= 100000:
        return False, "range: n must be between 2 and 100000"
    if len(second) != n - 1:
        return False, "count: expected n - 1 station limits"

    for i, token in enumerate(second, start=1):
        try:
            a_i = int(token)
        except ValueError:
            return False, "range: station limit is outside the supported range"
        if not i + 1 <= a_i <= n:
            return False, "range: station limit must be between i + 1 and n"

    return True, ""
