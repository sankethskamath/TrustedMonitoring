def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]
    if "\n" in text:
        return False, "format: expected exactly one line"

    import re

    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*",
        text,
    )
    if match is None:
        return False, "format: expected three ASCII integers on one line"

    values = []
    for token in match.groups():
        negative = token.startswith("-")
        digits = token[1:] if token[:1] in "+-" else token
        significant = digits.lstrip("0") or "0"
        if len(significant) > 3:
            return False, "range: integer is outside the allowed bounds"
        value = int(significant)
        values.append(-value if negative else value)

    w, h, k = values
    if not (3 <= w <= 100 and 3 <= h <= 100):
        return False, "range: dimensions must be between 3 and 100"
    if not (1 <= k <= (min(w, h) + 1) // 4):
        return False, "range: invalid number of rings"

    return True, ""
