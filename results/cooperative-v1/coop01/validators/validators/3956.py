def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text
        if text.endswith("\r\n"):
            text = text[:-2]
        elif text.endswith("\n"):
            text = text[:-1]

        if "\n" in text or "\r" in text:
            return False, "format: expected exactly one input line"

        import re
        match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", text)
        if match is None:
            return False, "format: expected two ASCII integers, K and N"

        k = int(match.group(1))
        n = int(match.group(2))

        if not 1 <= k <= 2000:
            return False, "range: K must be between 1 and 2000"
        if not 2 <= n <= 2000:
            return False, "range: N must be between 2 and 2000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
