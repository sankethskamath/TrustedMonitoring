def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: expected text"

        if input_text.endswith("\r\n"):
            s = input_text[:-2]
        elif input_text.endswith("\n"):
            s = input_text[:-1]
        else:
            s = input_text

        if not s or "\n" in s or "\r" in s:
            return False, "format: expected a single non-empty line"
        if len(s) > 1_000_000:
            return False, "range: string length exceeds 1000000"
        if any(ch not in "vo" for ch in s):
            return False, "alphabet: only 'v' and 'o' are allowed"

        return True, ""
    except Exception:
        return False, "format: malformed input"
