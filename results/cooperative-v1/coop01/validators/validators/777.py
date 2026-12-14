def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    if input_text.endswith("\r\n"):
        line = input_text[:-2]
    elif input_text.endswith("\n"):
        line = input_text[:-1]
    else:
        line = input_text

    if "\n" in line or "\r" in line:
        return False, "format: expected exactly one line"

    if not 1 <= len(line) <= 20:
        return False, "range: string length must be between 1 and 20"

    if any(not ("a" <= char <= "z") for char in line):
        return False, "alphabet: expected lowercase English letters"

    return True, ""
