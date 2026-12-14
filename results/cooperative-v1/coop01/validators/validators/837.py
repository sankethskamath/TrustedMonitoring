def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    match = re.fullmatch(
        r"[\t ]*([+-]?[0-9]+)[\t ]+([+-]?[0-9]+)[\t ]+([+-]?[0-9]+)[\t ]*",
        text,
    )
    if match is None:
        return False, "format: expected three ASCII integers on one line"

    limits = (10**7, 10**9, 10**9)
    names = ("n", "x", "y")

    for token, limit, name in zip(match.groups(), limits, names):
        negative = token.startswith("-")
        digits = token[1:] if token[:1] in "+-" else token
        significant = digits.lstrip("0") or "0"

        if negative or significant == "0":
            return False, f"range: {name} must be positive"
        if len(significant) > len(str(limit)):
            return False, f"range: {name} exceeds its maximum"
        if len(significant) == len(str(limit)) and significant > str(limit):
            return False, f"range: {name} exceeds its maximum"

    return True, ""
