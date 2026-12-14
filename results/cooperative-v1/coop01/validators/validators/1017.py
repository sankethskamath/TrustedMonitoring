def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one input line"

    text = text.strip(" \t")
    if not text:
        return False, "format: expected one integer"

    value = 0
    for ch in text:
        if ch < "0" or ch > "9":
            return False, "format: expected one ASCII decimal integer"
        value = min(1_000_000_001, value * 10 + ord(ch) - ord("0"))

    if not 1 <= value <= 1_000_000_000:
        return False, "range: n must be from 1 to 10^9"

    return True, ""
