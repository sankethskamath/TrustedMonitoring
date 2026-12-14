def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    line = input_text
    if line.endswith("\n"):
        line = line[:-1]
        if line.endswith("\r"):
            line = line[:-1]

    if "\n" in line or "\r" in line:
        return False, "format: expected exactly one line"

    if not 1 <= len(line) <= 10**6:
        return False, "range: sequence length must be between 1 and 10^6"

    if any(ch not in "MF" for ch in line):
        return False, "alphabet: sequence may contain only M and F"

    return True, ""
