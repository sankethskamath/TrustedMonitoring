def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if any(ch != " " and ch != "\n" and not ("0" <= ch <= "9") for ch in text):
        return False, "format: only ASCII digits and spaces are allowed"

    if text.endswith("\n"):
        text = text[:-1]
    lines = text.split("\n")
    if not lines or not lines[0]:
        return False, "format: missing first line"

    def tokens_on_line(line: str) -> list[str]:
        return [token for token in line.split(" ") if token]

    def bounded_integer(token: str, low: int, high: int) -> int | None:
        significant = token.lstrip("0") or "0"
        if len(significant) > 3:
            return None
        value = int(significant)
        return value if low <= value <= high else None

    first = tokens_on_line(lines[0])
    if len(first) != 1:
        return False, "format: first line must contain one integer"
    n = bounded_integer(first[0], 2, 30)
    if n is None:
        return False, "range: n must be between 2 and 30"

    if len(lines) != n + 1:
        return False, "count: expected exactly n team lines"

    for i in range(1, n + 1):
        fields = tokens_on_line(lines[i])
        if len(fields) != 2:
            return False, "format: each team line must contain two integers"
        h = bounded_integer(fields[0], 1, 100)
        a = bounded_integer(fields[1], 1, 100)
        if h is None or a is None:
            return False, "range: uniform colors must be between 1 and 100"
        if h == a:
            return False, "promise: home and guest colors must differ"

    return True, ""
