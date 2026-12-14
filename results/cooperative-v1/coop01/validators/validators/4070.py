def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    parts = re.findall(r"[^ \t\n\r\v\f]+", input_text)
    if len(parts) != 1:
        return False, "format: expected a single integer"

    token = parts[0]
    if re.fullmatch(r"[+-]?[0-9]+", token) is None:
        return False, "format: malformed integer"

    negative = token.startswith("-")
    digits = token[1:] if token[:1] in "+-" else token
    magnitude = digits.lstrip("0") or "0"

    if negative and magnitude != "0":
        return False, "range: n must be between 0 and 2000000000"
    if len(magnitude) > 10 or (len(magnitude) == 10 and magnitude > "2000000000"):
        return False, "range: n must be between 0 and 2000000000"

    return True, ""
