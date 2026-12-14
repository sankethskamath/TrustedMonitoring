def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text
        if text.endswith("\r\n"):
            text = text[:-2]
        elif text.endswith("\n"):
            text = text[:-1]

        if not text:
            return False, "format: expected one integer line"
        if "\n" in text or "\r" in text:
            return False, "format: expected exactly one line"
        if any(ch < "0" or ch > "9" for ch in text):
            return False, "format: expected an ASCII integer"
        if len(text) > 1 and text[0] == "0":
            return False, "format: leading zeroes are not allowed"
        if len(text) > 100001 or (
            len(text) == 100001 and text != "1" + "0" * 100000
        ):
            return False, "range: n must be at most 10^(10^5)"
        return True, ""
    except Exception:
        return False, "format: malformed input"
