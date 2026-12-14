def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: expected text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one line"
    if not text:
        return False, "count: string must be non-empty"
    if len(text) > 5000:
        return False, "range: string length exceeds 5000"
    if any(ch < "a" or ch > "z" for ch in text):
        return False, "alphabet: expected lowercase English letters"

    return True, ""
