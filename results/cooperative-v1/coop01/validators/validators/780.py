def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    if not text:
        return False, "format: expected one nonempty line"
    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one line"
    if any(ch < "0" or ch > "9" for ch in text):
        return False, "alphabet: expected decimal digits only"
    if not 1 <= len(text) <= 2_000_000:
        return False, "count: string length must be between 1 and 2000000"
    if text[0] != "0":
        return False, "promise: first digit must be 0"

    return True, ""
