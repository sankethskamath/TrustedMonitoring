def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    if not text or "\n" in text or "\r" in text:
        return False, "format: expected exactly one non-empty line"

    if not all("a" <= ch <= "z" for ch in text):
        return False, "alphabet: username must contain only lowercase English letters"

    if len(text) > 100:
        return False, "range: username must contain at most 100 letters"

    return True, ""
