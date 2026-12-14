def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    line = input_text
    if line.endswith("\n"):
        line = line[:-1]
        if line.endswith("\r"):
            line = line[:-1]

    if len(line) != 7:
        return False, "format: expected exactly one 7-character line"
    if line[0] != "A" or any(ch not in "0123456789" for ch in line[1:]):
        return False, "format: expected A followed by six ASCII digits"

    return True, ""
