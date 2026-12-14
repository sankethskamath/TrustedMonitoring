import re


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

    first = lines[0].strip(" \t")
    if not re.fullmatch(r"[0-9]+", first):
        return False, "format: first line must contain one integer"

    n_digits = first.lstrip("0") or "0"
    if len(n_digits) > 6 or (len(n_digits) == 6 and n_digits > "100000"):
        return False, "range: n must be between 1 and 100000"
    n = int(n_digits)
    if n < 1:
        return False, "range: n must be between 1 and 100000"

    second = lines[1].strip(" \t")
    if not re.fullmatch(r"[0-9]+(?:[ \t]+[0-9]+)*", second):
        return False, "format: second line must contain integers"
    tokens = re.split(r"[ \t]+", second)
    if len(tokens) != n:
        return False, "count: expected exactly n prize positions"

    previous = None
    for token in tokens:
        digits = token.lstrip("0") or "0"
        if len(digits) > 6 or (len(digits) == 6 and digits > "999999"):
            return False, "range: prize position must be between 2 and 999999"
        position = int(digits)
        if position < 2 or position > 999999:
            return False, "range: prize position must be between 2 and 999999"
        if previous is not None and position == previous:
            return False, "distinctness: prize positions must be distinct"
        if previous is not None and position < previous:
            return False, "order: prize positions must be ascending"
        previous = position

    return True, ""
