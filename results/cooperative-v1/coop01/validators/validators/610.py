import re

def validate(input_text: str) -> tuple[bool, str]:
    s = input_text
    if s.endswith("\r\n"):
        s = s[:-2]
    elif s.endswith("\n"):
        s = s[:-1]

    if "\n" in s or "\r" in s:
        return False, "structure: expected exactly one input line"

    match = re.fullmatch(r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*", s)
    if match is None:
        return False, "format: expected two space-separated ASCII integers"

    n, m = map(int, match.groups())
    if not (1 <= n <= 10**5 and 1 <= m <= 10**5):
        return False, "range: n and m must be between 1 and 100000"
    return True, ""
