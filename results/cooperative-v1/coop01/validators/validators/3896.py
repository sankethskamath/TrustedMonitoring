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
    if any(ch not in "01" for ch in text):
        return False, "alphabet: expected only ASCII binary digits"
    if not 1 <= len(text) <= 100:
        return False, "range: binary number length must be from 1 to 100"

    return True, ""
