def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    lines = input_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()  # Permit one ordinary trailing newline.

    if not lines:
        return False, "format: missing header"

    integer = r"[+-]?[0-9]+"
    header_pattern = re.compile(r"[ \t]*(" + integer + r")[ \t]+(" + integer + r")[ \t]*")
    record_pattern = re.compile(r"[ \t]*(" + integer + r")[ \t]+(" + integer + r")[ \t]*")

    def clean_line(line: str) -> str:
        # Accept CRLF line endings, but not embedded or standalone carriage returns.
        if line.endswith("\r"):
            line = line[:-1]
        return line

    match = header_pattern.fullmatch(clean_line(lines[0]))
    if match is None:
        return False, "format: expected two integers on the first line"

    try:
        n, m = map(int, match.groups())
    except ValueError:
        return False, "format: invalid integer"

    if not (1 <= n <= 10**8):
        return False, "range: n must be between 1 and 10^8"
    if not (1 <= m <= 10**5):
        return False, "range: m must be between 1 and 10^5"
    if len(lines) != m + 1:
        return False, "count: expected exactly m note lines"

    previous_day = 0
    for i in range(1, m + 1):
        match = record_pattern.fullmatch(clean_line(lines[i]))
        if match is None:
            return False, "format: each note line must contain two integers"
        try:
            day, height = map(int, match.groups())
        except ValueError:
            return False, "format: invalid integer"

        if not (1 <= day <= n):
            return False, "range: note day must be between 1 and n"
        if not (0 <= height <= 10**8):
            return False, "range: note height must be between 0 and 10^8"
        if day <= previous_day:
            return False, "order: note days must be strictly increasing"
        previous_day = day

    return True, ""
