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

    integer_line = re.fullmatch(r"[ \t]*[0-9]+[ \t]*", lines[0])
    if integer_line is None:
        return False, "format: first line must contain one integer"

    n_token = re.search(r"[0-9]+", lines[0]).group()
    n_digits = n_token.lstrip("0") or "0"
    if len(n_digits) > 6:
        return False, "range: n must be between 1 and 100000"
    n = int(n_digits)
    if not 1 <= n <= 100000:
        return False, "range: n must be between 1 and 100000"

    if re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", lines[1]) is None:
        return False, "format: second line must contain integers"

    bills = re.findall(r"[0-9]+", lines[1])
    if len(bills) != n:
        return False, "count: expected exactly n bills"

    for bill in bills:
        if (bill.lstrip("0") or "0") not in {"25", "50", "100"}:
            return False, "alphabet: each bill must be 25, 50, or 100"

    return True, ""
