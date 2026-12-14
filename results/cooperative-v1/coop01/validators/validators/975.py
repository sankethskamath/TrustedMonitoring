def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 3:
        return False, "format: expected exactly three lines"

    n_text = lines[0]
    if not n_text or any(ch < "0" or ch > "9" for ch in n_text):
        return False, "format: n must be an ASCII integer"

    significant = n_text.lstrip("0")
    if not significant:
        return False, "range: n must be between 1 and 1000"
    if len(significant) > 4:
        return False, "range: n must be between 1 and 1000"
    n = int(significant)
    if not 1 <= n <= 1000:
        return False, "range: n must be between 1 and 1000"

    for i, card in enumerate(lines[1:], start=1):
        if len(card) != n:
            return False, f"count: card on line {i + 1} must contain exactly n digits"
        if any(ch < "0" or ch > "9" for ch in card):
            return False, f"alphabet: card on line {i + 1} must contain only ASCII digits"

    return True, ""
