def validate(input_text: str) -> tuple[bool, str]:
    try:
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

        number, commands = lines
        if not number or any(ch < "0" or ch > "9" for ch in number):
            return False, "format: n must be an ASCII integer"

        significant = number.lstrip("0")
        if not significant:
            return False, "range: n must be between 1 and 100"
        if len(significant) > 3 or int(significant) > 100:
            return False, "range: n must be between 1 and 100"
        n = int(significant)

        if len(commands) != n:
            return False, "count: command sequence length must equal n"
        if any(ch not in "UDLR" for ch in commands):
            return False, "alphabet: commands must use only U, D, L, R"

        return True, ""
    except Exception:
        return False, "format: malformed input"
