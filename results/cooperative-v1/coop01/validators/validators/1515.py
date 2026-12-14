import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    match = re.fullmatch(r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*", text)
    if match is None:
        return False, "format: expected exactly two integers on one line"

    def parse_bounded(token: str, limit: int):
        negative = token.startswith("-")
        digits = token[1:] if token[:1] in "+-" else token
        normalized = digits.lstrip("0") or "0"
        if negative and normalized != "0":
            return None
        limit_text = str(limit)
        if len(normalized) > len(limit_text) or (
            len(normalized) == len(limit_text) and normalized > limit_text
        ):
            return None
        return int(normalized)

    p = parse_bounded(match.group(1), 1_000_000)
    if p is None or p < 1:
        return False, "range: p must be between 1 and 1000000"

    x = parse_bounded(match.group(2), 9)
    if x is None or x < 1:
        return False, "range: x must be between 1 and 9"

    return True, ""
