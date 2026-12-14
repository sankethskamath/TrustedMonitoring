def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 4:
        return False, "count: expected exactly four lines"

    for line in lines:
        if len(line) != 2:
            return False, "format: each line must contain exactly two characters"
        if any(ch not in "ABCX" for ch in line):
            return False, "alphabet: only A, B, C, and X are allowed"

    for start in (0, 2):
        cells = lines[start] + lines[start + 1]
        if len(set(cells)) != 4:
            return False, "distinctness: each puzzle must contain each symbol exactly once"

    return True, ""
