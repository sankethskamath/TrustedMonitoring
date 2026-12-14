def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one input line"

    line = text.strip(" \t")
    parts = line.split()
    if len(parts) != 2 or any(
        not token or any(ch < "0" or ch > "9" for ch in token)
        for token in parts
    ):
        return False, "format: expected two ASCII integers"

    a, b = map(int, parts)
    if not (1 <= a <= 10**9 and 1 <= b <= 10**9):
        return False, "range: a and b must be between 1 and 10^9"

    return True, ""
