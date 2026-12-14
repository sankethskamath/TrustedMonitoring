def validate(input_text: str) -> tuple[bool, str]:
    s = input_text
    if s.endswith("\r\n"):
        s = s[:-2]
    elif s.endswith("\n"):
        s = s[:-1]

    if not s or "\n" in s or "\r" in s:
        return False, "format: expected exactly one input line"

    parts = s.split(" ")
    if len(parts) != 4 or any(not p for p in parts):
        return False, "format: expected four space-separated integers"
    if any(not p.isascii() or not p.isdigit() for p in parts):
        return False, "format: expected ASCII decimal integers"

    k, a, b, v = map(int, parts)
    if not 2 <= k <= 1000:
        return False, "range: k must be from 2 to 1000"
    if not 1 <= a <= 1000:
        return False, "range: a must be from 1 to 1000"
    if not 1 <= b <= 1000:
        return False, "range: b must be from 1 to 1000"
    if not 1 <= v <= 1000:
        return False, "range: v must be from 1 to 1000"
    return True, ""
