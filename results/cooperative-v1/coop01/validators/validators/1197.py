def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    line = input_text
    if line.endswith("\n"):
        line = line[:-1]
        if line.endswith("\r"):
            line = line[:-1]

    if any(ch not in "*?012" for ch in line):
        return False, "alphabet: only '*', '?', '0', '1', and '2' are allowed"
    if not 1 <= len(line) <= 10**6:
        return False, "count: sequence length must be between 1 and 1000000"

    return True, ""
