def validate(input_text: str) -> tuple[bool, str]:
    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    def parse_line(line: str):
        if not line or line.strip(" ") == "":
            return None
        if line.startswith(" ") or line.endswith(" "):
            line = line.strip(" ")
        fields = line.split(" ")
        if any(not field for field in fields):
            fields = [field for field in fields if field]
        if any(not field.isascii() or not field.isdigit() for field in fields):
            return None
        return [int(field) for field in fields]

    first = parse_line(lines[0])
    if first is None or len(first) != 2:
        return False, "format: first line must contain two integers"
    n, k = first
    if not (1 <= k <= n <= 2200):
        return False, "range: require 1 <= k <= n <= 2200"

    second = parse_line(lines[1])
    if second is None or len(second) != n:
        return False, "count: second line must contain exactly n integers"
    if any(not (1 <= value <= 10**4) for value in second):
        return False, "range: each sequence value must be between 1 and 10000"

    return True, ""
