def validate(input_text: str) -> tuple[bool, str]:
    try:
        if input_text.endswith("\r\n"):
            token = input_text[:-2]
        elif input_text.endswith("\n"):
            token = input_text[:-1]
        else:
            token = input_text

        if not token or any(ch < "0" or ch > "9" for ch in token):
            return False, "format: expected one decimal integer"

        value = token.lstrip("0")
        if not value:
            return False, "range: N must be at least 1"
        if len(value) > 6 or (len(value) == 6 and value > "200000"):
            return False, "range: N must be at most 200000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
