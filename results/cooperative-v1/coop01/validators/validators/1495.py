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

    if not lines[0].isascii() or not lines[0].isdigit():
        return False, "format: first line must contain one ASCII integer"

    n_text = lines[0].lstrip("0") or "0"
    if len(n_text) > 5 or (len(n_text) == 5 and n_text > "10000"):
        return False, "range: n must be between 1 and 100000"
    n = int(n_text)
    if n < 1:
        return False, "range: n must be between 1 and 100000"

    data_line = lines[1]
    if not data_line.isascii() or not __import__("re").fullmatch(
        r"[0-9]+(?: +[0-9]+)*", data_line
    ):
        return False, "format: second line must contain space-separated ASCII integers"

    values = __import__("re").findall(r"[0-9]+", data_line)
    if len(values) != n:
        return False, "count: second line must contain exactly n integers"

    for value in values:
        canonical = value.lstrip("0") or "0"
        if len(canonical) > 6 or (len(canonical) == 6 and canonical > "100000"):
            return False, "range: each volume must be between 1 and 100000"
        if canonical == "0":
            return False, "range: each volume must be between 1 and 100000"

    return True, ""
