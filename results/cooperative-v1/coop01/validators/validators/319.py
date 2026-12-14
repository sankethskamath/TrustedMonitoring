def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    # Accept LF and CRLF line endings, but reject bare carriage returns.
    if "\r" in input_text:
        for i, ch in enumerate(input_text):
            if ch == "\r" and (i + 1 == len(input_text) or input_text[i + 1] != "\n"):
                return False, "format: bare carriage return"

    text = input_text.replace("\r\n", "\n")
    lines = text.split("\n")
    if lines and lines[-1] == "" and text.endswith("\n"):
        lines.pop()

    if not lines:
        return False, "format: missing first line"

    header = lines[0]
    parts = header.split()
    if len(parts) != 2 or any(not part.isascii() or not part.isdigit() for part in parts):
        return False, "format: first line must contain two integers"

    n, m = map(int, parts)
    if not (1 <= n <= 2000 and 1 <= m <= 2000):
        return False, "range: n and m must be between 1 and 2000"

    if len(lines) != n + 1:
        return False, "count: expected exactly n matrix rows"

    covered = bytearray(m)
    for row_index, row in enumerate(lines[1:], 1):
        if len(row) != m or any(ch not in "01" for ch in row):
            return False, f"format: row {row_index} must contain exactly m binary characters"
        for j, ch in enumerate(row):
            if ch == "1":
                covered[j] = 1

    if not all(covered):
        return False, "promise: every lamp must be connected to at least one switch"

    return True, ""
