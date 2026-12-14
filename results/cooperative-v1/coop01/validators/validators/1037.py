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

    def fields(line: str) -> list[str] | None:
        parts = line.strip(" \t").split()
        if not parts or any(not part.isascii() or not part.isdigit() for part in parts):
            return None
        return parts

    first = fields(lines[0])
    if first is None or len(first) != 1:
        return False, "format: first line must contain one integer"

    n_text = first[0].lstrip("0") or "0"
    n = int(n_text)
    if not 2 <= n <= 2000:
        return False, "range: N must be between 2 and 2000"

    values = fields(lines[1])
    if values is None:
        return False, "format: second line must contain integers"
    if len(values) != n:
        return False, "count: expected exactly N activeness values"

    for value in values:
        normalized = value.lstrip("0") or "0"
        if len(normalized) > 10 or (len(normalized) == 10 and normalized > "1000000000"):
            return False, "range: activeness values must be between 1 and 1000000000"
        if normalized == "0":
            return False, "range: activeness values must be between 1 and 1000000000"

    return True, ""
