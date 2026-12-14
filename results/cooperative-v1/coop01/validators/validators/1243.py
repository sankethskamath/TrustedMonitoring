def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    if any(ord(ch) > 127 for ch in input_text):
        return False, "alphabet: input must use ASCII characters"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    if any(ch not in "0123456789 \t\n" for ch in text):
        return False, "format: unexpected character"

    if text.endswith("\n"):
        text = text[:-1]
    lines = text.split("\n")
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    first = lines[0].split()
    if len(first) != 1:
        return False, "format: first line must contain one integer"

    n_digits = first[0].lstrip("0")
    if not n_digits:
        return False, "range: n must be at least 1"
    if len(n_digits) > 5:
        return False, "range: n must be at most 50000"
    n = int(n_digits)
    if n > 50000:
        return False, "range: n must be at most 50000"

    values = lines[1].split()
    if len(values) != n:
        return False, "count: expected exactly n match counts"

    total = 0
    for token in values:
        digits = token.lstrip("0")
        if len(digits) > 10:
            return False, "range: match counts must not exceed 1000000000"
        value = int(digits) if digits else 0
        if value > 1_000_000_000:
            return False, "range: match counts must not exceed 1000000000"
        total += value

    if total % n != 0:
        return False, "promise: total number of matches must be divisible by n"

    return True, ""
