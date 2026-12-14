def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if not lines or not lines[0].strip(" \t"):
        return False, "format: missing test count"

    def parse_line(line: str, expected: int):
        stripped = line.strip(" \t")
        if not stripped:
            return None
        tokens = __import__("re").split(r"[ \t]+", stripped)
        if len(tokens) != expected:
            return None
        values = []
        for token in tokens:
            if not token or any(c not in "+-0123456789" for c in token):
                return None
            if token in ("+", "-"):
                return None
            try:
                values.append(int(token, 10))
            except Exception:
                return None
        return values

    first = parse_line(lines[0], 1)
    if first is None:
        return False, "format: expected one integer on the first line"
    t = first[0]
    if not 1 <= t <= 100:
        return False, "range: test count must be between 1 and 100"
    if len(lines) != t + 1:
        return False, "count: expected exactly one line per test case"

    for i in range(1, t + 1):
        values = parse_line(lines[i], 4)
        if values is None:
            return False, f"format: test case {i} must contain four integers"
        if any(value < 0 or value > 10**9 for value in values):
            return False, f"range: test case {i} values must be between 0 and 10^9"

    return True, ""
