def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one line"
    if len(text) != 4:
        return False, "format: expected exactly four digits"
    if any(ch < "0" or ch > "9" for ch in text):
        return False, "alphabet: expected ASCII digits"

    return True, ""
