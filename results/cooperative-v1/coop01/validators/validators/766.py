def validate(input_text: str) -> tuple[bool, str]:
    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one line"

    if not text:
        return False, "range: string length must be between 1 and 100000"
    if not all("a" <= ch <= "z" for ch in text):
        return False, "alphabet: expected lowercase Latin letters"
    if len(text) > 100000:
        return False, "range: string length must be between 1 and 100000"

    return True, ""
