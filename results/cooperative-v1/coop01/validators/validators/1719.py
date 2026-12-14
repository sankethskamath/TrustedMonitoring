def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    if input_text.endswith("\r\n"):
        token = input_text[:-2]
    elif input_text.endswith("\n"):
        token = input_text[:-1]
    else:
        token = input_text

    if not token or any(ch < "0" or ch > "9" for ch in token):
        return False, "format: expected one ASCII integer line"

    n = int(token)
    if not 3 <= n <= 100:
        return False, "range: N must be between 3 and 100"

    return True, ""
