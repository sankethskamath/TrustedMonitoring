def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    import re

    int_pattern = re.compile(r"[+-]?[0-9]+\Z")

    first = lines[0].strip(" \t")
    first_tokens = re.split(r"[ \t]+", first) if first else []
    if len(first_tokens) != 1 or not int_pattern.fullmatch(first_tokens[0]):
        return False, "format: first line must contain one integer"

    token = first_tokens[0]
    negative = token.startswith("-")
    digits = token[1:] if token[:1] in "+-" else token
    canonical = digits.lstrip("0") or "0"
    if negative and canonical != "0":
        return False, "range: n must be between 2 and 150000"
    if len(canonical) > 6:
        return False, "range: n must be between 2 and 150000"
    n = int(canonical)
    if not 2 <= n <= 150000:
        return False, "range: n must be between 2 and 150000"

    second = lines[1].strip(" \t")
    values = re.split(r"[ \t]+", second) if second else []
    if len(values) != n:
        return False, "count: expected exactly n array elements"

    for value in values:
        if not int_pattern.fullmatch(value):
            return False, "format: array elements must be integers"
        negative = value.startswith("-")
        digits = value[1:] if value[:1] in "+-" else value
        canonical = digits.lstrip("0") or "0"
        if negative and canonical != "0":
            return False, "range: array elements must be between 1 and 1000000000"
        if canonical == "0":
            return False, "range: array elements must be between 1 and 1000000000"
        if len(canonical) > 10 or (
            len(canonical) == 10 and canonical > "1000000000"
        ):
            return False, "range: array elements must be between 1 and 1000000000"

    return True, ""
