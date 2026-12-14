def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    if input_text.endswith("\n"):
        text = input_text[:-1]
        if text.endswith("\r"):
            text = text[:-1]
    else:
        text = input_text

    if "\n" in text or "\r" in text:
        return False, "format: expected one line"

    if not 1 <= len(text) <= 100_000:
        return False, "range: string length must be between 1 and 100000"

    allowed = ".,;0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if any(ch not in allowed for ch in text):
        return False, "alphabet: invalid character"

    return True, ""
