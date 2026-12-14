def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    if not lines:
        return False, "format: missing size line"

    size_field = lines[0].strip(" \t")
    if not size_field or any(ch < "0" or ch > "9" for ch in size_field):
        return False, "format: size must be an ASCII integer"

    n = int(size_field)
    if not 3 <= n <= 100:
        return False, "range: size must be from 3 to 100"

    if len(lines) != n + 1:
        return False, "count: expected exactly n board rows"

    for row in lines[1:]:
        if len(row) != n:
            return False, "format: each board row must contain exactly n characters"
        if any(ch not in ".#" for ch in row):
            return False, "alphabet: board rows may contain only '.' and '#'"

    return True, ""
