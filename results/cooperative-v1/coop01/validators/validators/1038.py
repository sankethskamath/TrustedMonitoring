def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one input line"

    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*",
        text,
    )
    if match is None:
        return False, "format: expected two decimal integers on one line"

    values = []
    for token in match.groups():
        negative = token.startswith("-")
        digits = token[1:] if token[:1] in "+-" else token
        digits = digits.lstrip("0") or "0"
        if len(digits) > 13:
            return False, "range: value outside 0..10^12"
        value = int(digits)
        if negative and value:
            return False, "range: value outside 0..10^12"
        values.append(value)

    a, b = values
    if not (0 <= a <= b <= 10**12):
        return False, "range: require 0 <= A <= B <= 10^12"

    return True, ""
