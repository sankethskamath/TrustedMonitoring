def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"
        if any(ord(ch) > 127 for ch in input_text):
            return False, "format: non-ASCII character"

        text = input_text
        if text.endswith("\r\n"):
            text = text[:-2]
        elif text.endswith("\n"):
            text = text[:-1]

        if "\n" in text or "\r" in text:
            return False, "format: expected exactly one input line"

        parts = text.split()
        if len(parts) != 2:
            return False, "format: expected N and L"

        for token in parts:
            number = token[1:] if token.startswith("-") else token
            if not number or any(ch < "0" or ch > "9" for ch in number):
                return False, "format: expected ASCII integers"

        n, l = map(int, parts)
        if not 2 <= n <= 200:
            return False, "range: N must be between 2 and 200"
        if not -100 <= l <= 100:
            return False, "range: L must be between -100 and 100"

        return True, ""
    except Exception:
        return False, "format: malformed input"
