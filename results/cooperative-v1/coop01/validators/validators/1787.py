def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    if input_text.endswith("\r\n"):
        s = input_text[:-2]
    elif input_text.endswith("\n"):
        s = input_text[:-1]
    else:
        s = input_text

    if "\n" in s or "\r" in s:
        return False, "format: expected exactly one line"

    if not 1 <= len(s) <= 100_000:
        return False, "range: string length must be between 1 and 100000"

    if any(ch < "a" or ch > "z" for ch in s):
        return False, "alphabet: expected lowercase Latin letters"

    return True, ""
