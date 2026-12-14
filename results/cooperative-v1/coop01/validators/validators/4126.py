def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one line"
    if not text:
        return False, "format: missing string"
    if any(not ("a" <= ch <= "z") for ch in text):
        return False, "alphabet: S must contain only lowercase English letters"
    if not (3 <= len(text) <= 99) or len(text) % 2 == 0:
        return False, "range: length must be odd and between 3 and 99"

    return True, ""
