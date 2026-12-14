def validate(input_text: str) -> tuple[bool, str]:
    def fail(kind: str, detail: str) -> tuple[bool, str]:
        return False, f"{kind}: {detail}"

    if not isinstance(input_text, str):
        return fail("format", "input must be text")
    try:
        input_text.encode("ascii")
    except UnicodeEncodeError:
        return fail("format", "input must be ASCII")

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return fail("format", "invalid line ending")
    if text.endswith("\n"):
        text = text[:-1]
    lines = text.split("\n")
    if not lines or any(line == "" for line in lines):
        return fail("format", "missing or empty line")

    def tokens_on_line(line: str) -> list[str] | None:
        if any(not (ch in " \t" or "0" <= ch <= "9" or ch in "+-" or ch in "HV") for ch in line):
            return None
        stripped = line.strip(" \t")
        if not stripped:
            return None
        return stripped.split()

    def parse_int(token: str) -> int | None:
        digits = token[1:] if token.startswith(("+", "-")) else token
        if not digits or any(ch < "0" or ch > "9" for ch in digits):
            return None
        try:
            return int(token)
        except ValueError:
            return None

    header = tokens_on_line(lines[0])
    if header is None or len(header) != 3:
        return fail("format", "first line must contain exactly three integers")
    values = [parse_int(token) for token in header]
    if any(value is None for value in values):
        return fail("format", "invalid integer in first line")
    w, h, n = values

    if not (2 <= w <= 200_000 and 2 <= h <= 200_000):
        return fail("range", "w and h must be between 2 and 200000")
    if not (1 <= n <= 200_000):
        return fail("range", "n must be between 1 and 200000")
    if len(lines) != n + 1:
        return fail("count", "expected exactly n cut lines")

    horizontal = set()
    vertical = set()
    for i, line in enumerate(lines[1:], 1):
        fields = tokens_on_line(line)
        if fields is None or len(fields) != 2:
            return fail("format", f"cut line {i} must contain exactly two fields")
        direction, token = fields
        if direction not in ("H", "V"):
            return fail("format", f"invalid cut direction on line {i}")
        coordinate = parse_int(token)
        if coordinate is None:
            return fail("format", f"invalid cut coordinate on line {i}")
        limit = h if direction == "H" else w
        if not 1 <= coordinate <= limit - 1:
            return fail("range", f"cut coordinate out of range on line {i}")
        seen = horizontal if direction == "H" else vertical
        if coordinate in seen:
            return fail("distinctness", f"repeated cut on line {i}")
        seen.add(coordinate)

    return True, ""
