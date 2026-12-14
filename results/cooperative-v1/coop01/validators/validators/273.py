def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    line = input_text
    if line.endswith("\r\n"):
        line = line[:-2]
    elif line.endswith("\n"):
        line = line[:-1]

    if "\n" in line or "\r" in line:
        return False, "format: expected exactly one line"

    if not line or line[0] == " " or line[-1] == " ":
        return False, "format: expected two names on one line"

    names = [part for part in line.split(" ") if part]
    if len(names) != 2:
        return False, "format: expected two space-separated names"

    for name in names:
        if not 1 <= len(name) <= 10:
            return False, "range: each name must have length 1 to 10"
        if any(not ("a" <= char <= "z") for char in name):
            return False, "alphabet: names must contain lowercase English letters"

    return True, ""
