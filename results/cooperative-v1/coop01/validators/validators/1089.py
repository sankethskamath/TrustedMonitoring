def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one input line"

    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*",
        text,
    )
    if match is None:
        return False, "format: expected three integers on one line"

    def parse_bounded(token: str) -> int:
        sign = 1
        if token[0] in "+-":
            if token[0] == "-":
                sign = -1
            token = token[1:]
        value = 0
        for char in token:
            value = min(200001, value * 10 + ord(char) - ord("0"))
        return sign * value

    n, m, k = (parse_bounded(token) for token in match.groups())

    if n <= 0 or m <= 0:
        return False, "range: N and M must be positive"
    cells = n * m
    if not 2 <= cells <= 200000:
        return False, "range: N*M must be between 2 and 200000"
    if not 2 <= k <= cells:
        return False, "range: K must be between 2 and N*M"

    return True, ""
