def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if len(text) != 1:
        return False, "format: expected exactly one letter"

    code = ord(text)
    if not (65 <= code <= 90 or 97 <= code <= 122):
        return False, "alphabet: expected an English letter A-Z or a-z"

    return True, ""
