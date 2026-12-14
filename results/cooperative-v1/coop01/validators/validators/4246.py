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

    for line in lines:
        if len(line) != 3:
            return False, "format: each string must have length 3"
        if any(ch not in "SCR" for ch in line):
            return False, "alphabet: strings may contain only S, C, and R"

    return True, ""
