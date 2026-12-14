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
    if not s or not t:
        return False, "format: strings must be nonempty"
    if any(not ("a" <= c <= "z") for c in s + t):
        return False, "alphabet: strings must contain only lowercase Latin letters"
    if len(s) > 3000:
        return False, "range: length of S must be at most 3000"
    if len(t) > len(s):
        return False, "range: length of T must not exceed length of S"

    return True, ""
