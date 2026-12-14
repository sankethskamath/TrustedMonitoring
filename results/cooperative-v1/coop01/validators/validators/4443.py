def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    if input_text.endswith("\r\n"):
        value = input_text[:-2]
    elif input_text.endswith("\n"):
        value = input_text[:-1]
    else:
        value = input_text

    if "\n" in value or "\r" in value:
        return False, "format: expected exactly one line"

    if len(value) != 1:
        return False, "format: expected exactly one character"

    if not ("a" <= value <= "y"):
        return False, "alphabet: expected a lowercase English letter other than z"

    return True, ""
