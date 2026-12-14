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

    def tokens_on_line(line: str) -> list[str] | None:
        stripped = line.strip(" ")
        if not stripped:
            return None
        tokens = stripped.split(" ")
        return [token for token in tokens if token] if all(
            ch == " " or ch in "0123456789+-" for ch in line
        ) else None

    def parse_integer(token: str, maximum: int) -> int | None:
        if not token:
            return None
        sign = 1
        body = token
        if body[0] in "+-":
            if body[0] == "-":
                sign = -1
            body = body[1:]
        if not body or any(ch not in "0123456789" for ch in body):
            return None
        significant = body.lstrip("0")
        if len(significant) > 3:
            return maximum + 1
        value = int(significant or "0") * sign
        return value

    first = tokens_on_line(lines[0])
    if first is None or len(first) != 1:
        return False, "format: first line must contain one integer"
    n = parse_integer(first[0], 100)
    if n is None:
        return False, "format: invalid integer for n"
    if not 1 <= n <= 100:
        return False, "range: n must be between 1 and 100"

    second = tokens_on_line(lines[1])
    if second is None:
        return False, "format: missing column heights"
    if len(second) != n:
        return False, "count: expected n column heights"

    for token in second:
        value = parse_integer(token, 100)
        if value is None:
            return False, "format: invalid column height"
        if not 1 <= value <= 100:
            return False, "range: column heights must be between 1 and 100"

    return True, ""
