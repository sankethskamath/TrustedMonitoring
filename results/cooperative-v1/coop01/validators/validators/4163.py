def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    lines = input_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    # Accept LF and CRLF line endings, but not bare or embedded carriage returns.
    lines = [line[:-1] if line.endswith("\r") else line for line in lines]

    import re

    if not lines or re.fullmatch(r"[ \t]*[0-9]+[ \t]*", lines[0]) is None:
        return False, "format: expected one integer on the first line"

    n_text = re.search(r"[0-9]+", lines[0]).group()
    n_normalized = n_text.lstrip("0") or "0"
    n = int(n_normalized) if len(n_normalized) <= 3 else 1000
    if not 3 <= n <= 100:
        return False, "range: N must be between 3 and 100"

    if len(lines) != n + 1:
        return False, "count: expected exactly N roll lines"

    roll_pattern = re.compile(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*")
    for i, line in enumerate(lines[1:], 1):
        match = roll_pattern.fullmatch(line)
        if match is None:
            return False, f"format: roll line {i} must contain exactly two integers"
        for value_text in match.groups():
            normalized = value_text.lstrip("0") or "0"
            value = int(normalized) if len(normalized) <= 2 else 100
            if not 1 <= value <= 6:
                return False, f"range: die value on roll line {i} must be between 1 and 6"

    return True, ""
