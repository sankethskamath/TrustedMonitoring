def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        def tokens(line: str) -> list[str] | None:
            if not line or any(ord(c) > 127 for c in line):
                return None
            stripped = line.strip(" \t")
            if not stripped:
                return None
            parts = stripped.split()
            if any(not part or any(c not in "+-0123456789" for c in part)
                   or part in ("+", "-")
                   or any(c in "+-" for c in part[1:])
                   for part in parts):
                return None
            return parts

        first = tokens(lines[0])
        if first is None or len(first) != 1:
            return False, "format: expected one integer on the first line"
        n = int(first[0])
        if not 1 <= n <= 10**5:
            return False, "range: N must be between 1 and 100000"

        second = tokens(lines[1])
        if second is None:
            return False, "format: expected the sequence on the second line"
        if len(second) != n:
            return False, "count: expected exactly N sequence values"

        for token in second:
            value = int(token)
            if not 1 <= value <= 10**9:
                return False, "range: sequence values must be between 1 and 1000000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
