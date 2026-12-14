def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    parts = input_text.split("\n")
    if parts[-1] == "":
        parts.pop()
    if len(parts) != 2:
        return False, "format: expected exactly two lines"

    lines = []
    for part in parts:
        if part.endswith("\r"):
            part = part[:-1]
        if "\r" in part:
            return False, "format: invalid line ending"
        lines.append(part)

    n_text, commands = lines
    if not n_text or any(ch < "0" or ch > "9" for ch in n_text):
        return False, "format: first line must be an ASCII integer"

    significant = n_text.lstrip("0") or "0"
    if len(significant) > 6 or (len(significant) == 6 and significant > "100000"):
        return False, "range: n must be between 1 and 100000"
    n = int(significant)
    if n < 1:
        return False, "range: n must be between 1 and 100000"

    if any(ch not in "LR" for ch in commands):
        return False, "alphabet: commands must contain only L or R"
    if len(commands) != n:
        return False, "count: command string length must equal n"

    return True, ""
