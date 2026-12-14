def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    line = input_text
    if line.endswith("\n"):
        line = line[:-1]
        if line.endswith("\r"):
            line = line[:-1]

    if "\n" in line or "\r" in line:
        return False, "format: expected exactly one input line"

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", line)
    if match is None:
        return False, "format: expected two decimal integers on one line"

    a, b = map(int, match.groups())
    if not (1 <= a <= 10**18 and 1 <= b <= 10**18):
        return False, "range: integers must be between 1 and 10^18"
    if a > b:
        return False, "order: a must not exceed b"

    return True, ""
