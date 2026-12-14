def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    s, t = lines
    for word in (s, t):
        if any(ch < "a" or ch > "z" for ch in word):
            return False, "alphabet: words must contain only lowercase English letters"
        if not 1 <= len(word) <= 100:
            return False, "range: word length must be from 1 to 100"

    if s == t:
        return False, "distinctness: words must be different"

    return True, ""
