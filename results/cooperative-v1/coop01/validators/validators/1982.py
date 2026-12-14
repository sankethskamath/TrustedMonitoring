def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    lines = input_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()  # Allow one ordinary trailing newline.

    def fields(line: str) -> list[str]:
        if line.endswith("\r"):
            line = line[:-1]  # Accept CRLF line endings.
        line = line.strip(" \t")
        if not line:
            return []
        return line.split()

    def is_ascii_integer(token: str) -> bool:
        if not token:
            return False
        if token[0] in "+-":
            token = token[1:]
        return bool(token) and all("0" <= ch <= "9" for ch in token)

    if not lines:
        return False, "format: missing test count"

    first = fields(lines[0])
    if len(first) != 1 or not is_ascii_integer(first[0]):
        return False, "format: expected one integer on the first line"

    try:
        t = int(first[0])
    except ValueError:
        return False, "format: invalid test count"
    if not 1 <= t <= 10**5:
        return False, "range: test count must be between 1 and 100000"
    if len(lines) != t + 1:
        return False, "count: expected exactly t test-case lines"

    for i, line in enumerate(lines[1:], 1):
        row = fields(line)
        if len(row) != 2 or not all(is_ascii_integer(x) for x in row):
            return False, f"format: test case {i} must contain two integers"
        try:
            n, k = map(int, row)
        except ValueError:
            return False, f"format: invalid integer in test case {i}"
        if not (1 <= n <= 10**7 and 1 <= k <= 10**7):
            return False, f"range: values in test case {i} must be between 1 and 10000000"

    return True, ""
