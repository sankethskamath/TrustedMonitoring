def validate(input_text: str) -> tuple[bool, str]:
    def fail(reason: str) -> tuple[bool, str]:
        return False, reason

    if not isinstance(input_text, str):
        return fail("format: input must be text")
    if any(ord(ch) > 127 for ch in input_text):
        return fail("format: non-ASCII input")
    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return fail("format: invalid line ending")
    if any(ord(ch) < 32 and ch not in "\n\t" for ch in text):
        return fail("format: invalid control character")

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if not lines:
        return fail("format: missing dimensions")

    def integers(line: str, count: int):
        fields = line.split()
        if len(fields) != count or any(
            not field or any(ch < "0" or ch > "9" for ch in field)
            for field in fields
        ):
            return None
        return [int(field) for field in fields]

    dims = integers(lines[0], 2)
    if dims is None:
        return fail("format: expected two dimensions")
    h, w = dims
    if not (1 <= h <= 500 and 1 <= w <= 500):
        return fail("range: dimensions")

    if len(lines) < h + 2:
        return fail("count: missing grid or query count")
    for i in range(1, h + 1):
        row = lines[i]
        if len(row) != w:
            return fail("format: grid row length")
        if any(ch not in ".#" for ch in row):
            return fail("alphabet: grid rows must contain only '.' or '#'")

    q_fields = integers(lines[h + 1], 1)
    if q_fields is None:
        return fail("format: expected query count")
    q = q_fields[0]
    if not 1 <= q <= 100_000:
        return fail("range: query count")
    if len(lines) != h + 2 + q:
        return fail("count: expected exactly q query lines")

    for i in range(h + 2, len(lines)):
        query = integers(lines[i], 4)
        if query is None:
            return fail("format: each query must contain four integers")
        r1, c1, r2, c2 = query
        if not (1 <= r1 <= r2 <= h and 1 <= c1 <= c2 <= w):
            return fail("range: query coordinates")

    return True, ""
