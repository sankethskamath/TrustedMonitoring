def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*(?:\r?\n)?",
        input_text,
    )
    if match is None:
        return False, "format: expected two integers on one line"

    def bounded_integer(token: str) -> int | None:
        negative = token.startswith("-")
        digits = token.lstrip("+-").lstrip("0")
        if not digits:
            return 0
        if len(digits) > 6:
            return None
        value = int(digits)
        return -value if negative else value

    m = bounded_integer(match.group(1))
    r = bounded_integer(match.group(2))
    if m is None or not 1 <= m <= 10**5:
        return False, "range: m must be between 1 and 100000"
    if r is None or not 1 <= r <= 10:
        return False, "range: R must be between 1 and 10"

    return True, ""
