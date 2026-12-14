import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    line = input_text
    if line.endswith("\n"):
        line = line[:-1]
        if line.endswith("\r"):
            line = line[:-1]

    if "\n" in line or "\r" in line:
        return False, "format: expected exactly one input line"

    match = re.fullmatch(r"([0-9]+)[ \t]+([0-9]+)", line)
    if match is None:
        return False, "format: expected two ASCII integers on one line"

    a, b = map(int, match.groups())
    if not 0 <= a <= 100:
        return False, "range: A must be between 0 and 100"
    if not 2 <= b <= 1000:
        return False, "range: B must be between 2 and 1000"
    if b % 2:
        return False, "range: B must be even"

    return True, ""
