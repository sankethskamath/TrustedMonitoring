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
        return False, "format: expected exactly two lines"

    s, t = lines
    if not (1 <= len(s) <= 200 and 1 <= len(t) <= 200):
        return False, "range: string lengths must be from 1 to 200"
    if any(not ("a" <= c <= "z") for c in s + t):
        return False, "alphabet: strings must contain only lowercase Latin letters"

    j = 0
    for c in s:
        if j < len(t) and c == t[j]:
            j += 1
    if j != len(t):
        return False, "promise: t must be a subsequence of s"

    return True, ""
