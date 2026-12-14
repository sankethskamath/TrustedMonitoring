def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        parsed = []
        for line in lines:
            if any(ch not in " \t+-0123456789" for ch in line):
                return False, "format: invalid character"
            tokens = line.split()
            if any(not token.lstrip("+-").isascii() or not token.lstrip("+-").isdigit()
                   or token in ("+", "-") for token in tokens):
                return False, "format: expected ASCII integers"
            parsed.append([int(token) for token in tokens])

        if len(parsed[0]) != 4 or len(parsed[1]) != 2:
            return False, "count: expected four coordinates and two potion values"

        if any(not -100000 <= value <= 100000 for value in parsed[0]):
            return False, "range: coordinates must be in [-100000, 100000]"
        if any(not 1 <= value <= 100000 for value in parsed[1]):
            return False, "range: potion values must be in [1, 100000]"

        return True, ""
    except Exception:
        return False, "format: malformed input"
