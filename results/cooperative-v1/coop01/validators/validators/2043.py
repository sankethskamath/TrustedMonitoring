def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "" and text.endswith("\n"):
        lines.pop()
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    s, t = lines
    if not (1 <= len(s) <= 1000):
        return False, "count: length of s must be from 1 to 1000"
    if not (1 <= len(t) <= 1_000_000):
        return False, "count: length of t must be from 1 to 1000000"

    for name, value in (("s", s), ("t", t)):
        if any(not ("a" <= ch <= "z") for ch in value):
            return False, f"alphabet: {name} must contain only lowercase English letters"

    return True, ""
