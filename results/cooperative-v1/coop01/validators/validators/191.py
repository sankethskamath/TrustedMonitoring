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

    def parse_line(line: str, expected: int, label: str):
        if any(ch not in "0123456789+- \t" for ch in line):
            return None, f"format: invalid character on {label}"
        tokens = line.split()
        if len(tokens) != expected:
            return None, f"count: expected {expected} integers on {label}"

        values = []
        for token in tokens:
            digits = token[1:] if token[:1] in ("+", "-") else token
            if not digits or any(ch < "0" or ch > "9" for ch in digits):
                return None, f"format: invalid integer on {label}"
            try:
                values.append(int(token))
            except (ValueError, OverflowError):
                return None, f"format: invalid integer on {label}"
        return values, ""

    first, error = parse_line(lines[0], 2, "the first line")
    if error:
        return False, error
    n, k = first
    if not 2 <= n <= 100:
        return False, "range: n must be between 2 and 100"
    if not 1 <= k <= 10**9:
        return False, "range: k must be between 1 and 1000000000"

    second, error = parse_line(lines[1], n, "the second line")
    if error:
        return False, error
    if any(value not in (0, 1) for value in second):
        return False, "range: array elements must be 0 or 1"

    return True, ""
