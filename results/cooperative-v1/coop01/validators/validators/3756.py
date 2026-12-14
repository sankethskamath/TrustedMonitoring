import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 2:
        return False, "count: expected exactly two lines"

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", lines[0])
    if match is None:
        return False, "format: first line must contain two ASCII integers"

    def bounded_integer(token: str, maximum: int) -> int | None:
        significant = token.lstrip("0") or "0"
        limit = str(maximum)
        if len(significant) > len(limit) or (
            len(significant) == len(limit) and significant > limit
        ):
            return None
        return int(significant)

    n = bounded_integer(match.group(1), 200000)
    t = bounded_integer(match.group(2), 10**9)
    if n is None or n < 1:
        return False, "range: n must be from 1 to 200000"
    if t is None or t < 1:
        return False, "range: t must be from 1 to 1000000000"

    grade = lines[1]
    if re.fullmatch(r"[0-9]+\.[0-9]+", grade) is None:
        return False, "format: grade must be an ASCII decimal number"
    if len(grade) != n:
        return False, "count: grade length must equal n"
    if grade.endswith("0"):
        return False, "promise: grade representation must not end with 0"
    if not any(ch in "123456789" for ch in grade):
        return False, "promise: grade must be positive"

    return True, ""
