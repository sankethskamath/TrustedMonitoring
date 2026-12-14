def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected a single line"

    n = len(text)
    i = 0

    while i < n and text[i] in " \t":
        i += 1

    start = i
    while i < n and "0" <= text[i] <= "9":
        i += 1
    if i == start:
        return False, "format: expected two integers"
    first = text[start:i]

    separator_start = i
    while i < n and text[i] in " \t":
        i += 1
    if i == separator_start:
        return False, "format: expected two integers"

    start = i
    while i < n and "0" <= text[i] <= "9":
        i += 1
    if i == start:
        return False, "format: expected two integers"
    second = text[start:i]

    while i < n and text[i] in " \t":
        i += 1
    if i != n:
        return False, "format: unexpected extra input"

    def bounded_value(token: str) -> int:
        normalized = token.lstrip("0") or "0"
        if len(normalized) > 10:
            return 2_000_000_001
        return int(normalized)

    l = bounded_value(first)
    r = bounded_value(second)

    if l < 1 or l > 2_000_000_000 or r < 1 or r > 2_000_000_000:
        return False, "range: l and r must be in [1, 2000000000]"
    if l > r:
        return False, "order: l must not exceed r"

    return True, ""
