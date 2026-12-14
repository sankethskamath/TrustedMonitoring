def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one line"

    parts = text.split()
    if len(parts) != 2 or any(not part.isascii() or not part.isdigit() for part in parts):
        return False, "format: expected two ASCII integers on one line"

    n, k = map(int, parts)
    if not 2 <= n <= 5000:
        return False, "range: n must be between 2 and 5000"
    if not 1 <= k <= n:
        return False, "range: k must be between 1 and n"

    return True, ""
