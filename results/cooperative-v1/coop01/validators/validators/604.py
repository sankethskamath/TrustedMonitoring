def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        def tokens(line: str) -> list[str]:
            stripped = line.strip(" \t")
            return [] if not stripped else __import__("re").split(r"[ \t]+", stripped)

        first = tokens(lines[0])
        if len(first) != 1 or not first[0].isascii() or not first[0].lstrip("+-").isdigit():
            return False, "format: expected one integer on the first line"

        n = int(first[0])
        if not 1 <= n <= 10**5:
            return False, "range: n must be between 1 and 100000"

        values = tokens(lines[1])
        if len(values) != n:
            return False, "count: expected n array elements"

        for token in values:
            if not token.isascii() or not token.lstrip("+-").isdigit():
                return False, "format: array elements must be integers"
            value = int(token)
            if not -10**5 <= value <= 10**5:
                return False, "range: array elements must be between -100000 and 100000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
