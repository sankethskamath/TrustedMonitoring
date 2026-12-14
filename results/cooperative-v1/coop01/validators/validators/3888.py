def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "" and text.endswith("\n"):
        lines.pop()

    if not lines:
        return False, "format: missing input"

    tokens_by_line = []
    for line in lines:
        if any(not (ch.isdigit() and ch.isascii()) and ch not in " \t" for ch in line):
            return False, "format: expected ASCII integers"
        tokens = line.split()
        if not tokens:
            return False, "format: empty line"
        tokens_by_line.append(tokens)

    if len(tokens_by_line[0]) != 1:
        return False, "format: expected N on the first line"

    n_token = tokens_by_line[0][0]
    n_text = n_token.lstrip("0") or "0"
    if len(n_text) > 6 or (len(n_text) == 6 and n_text > "500000"):
        return False, "range: N must be between 1 and 500000"
    n = int(n_text)
    if n < 1:
        return False, "range: N must be between 1 and 500000"

    if len(tokens_by_line) != n + 1:
        return False, "count: expected one first row and N-1 first-column lines"
    if len(tokens_by_line[1]) != n:
        return False, "count: first row must contain N entries"

    for token in tokens_by_line[1]:
        if (token.lstrip("0") or "0") not in ("0", "1", "2"):
            return False, "range: boundary entries must be 0, 1, or 2"

    for row in tokens_by_line[2:]:
        if len(row) != 1:
            return False, "count: each remaining line must contain one entry"
        if (row[0].lstrip("0") or "0") not in ("0", "1", "2"):
            return False, "range: boundary entries must be 0, 1, or 2"

    return True, ""
