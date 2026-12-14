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
    if len(lines) != 3:
        return False, "format: expected exactly three lines"

    if re.fullmatch(r"[ \t]*[0-9]+[ \t]+[0-9]+[ \t]*", lines[0]) is None:
        return False, "format: expected N K"
    if re.fullmatch(r"[ \t]*[0-9]+[ \t]+[0-9]+[ \t]+[0-9]+[ \t]*", lines[1]) is None:
        return False, "format: expected R S P"

    try:
        n, k = map(int, lines[0].split())
        r, s, p = map(int, lines[1].split())
    except Exception:
        return False, "format: invalid integer"

    if not 2 <= n <= 10**5:
        return False, "range: N must be between 2 and 10^5"
    if not 1 <= k <= n - 1:
        return False, "range: K must be between 1 and N-1"
    if not all(1 <= value <= 10**4 for value in (r, s, p)):
        return False, "range: R, S, and P must be between 1 and 10^4"

    t = lines[2]
    if len(t) != n:
        return False, "count: T must have length N"
    if any(ch not in "rps" for ch in t):
        return False, "alphabet: T must contain only r, p, and s"

    return True, ""
