def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: expected text input"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one line"

    if not 1 <= len(text) <= 10**5:
        return False, "range: string length must be between 1 and 100000"

    if any(ch not in "bw" for ch in text):
        return False, "alphabet: string must contain only 'b' and 'w'"

    return True, ""
