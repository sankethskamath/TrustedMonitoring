def validate(input_text: str) -> tuple[bool, str]:
    try:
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

        a, b = lines
        if any(ch not in "01" for ch in a) or any(ch not in "01" for ch in b):
            return False, "alphabet: strings must contain only 0 and 1"

        if not 1 <= len(a) <= 200_000:
            return False, "range: invalid length of a"
        if not len(a) <= len(b) <= 200_000:
            return False, "range: invalid length of b"

        return True, ""
    except Exception:
        return False, "format: malformed input"
