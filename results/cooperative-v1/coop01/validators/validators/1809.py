def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        parts = input_text.split("\n")
        terminated = len(parts) > 1
        if terminated and parts[-1] == "":
            parts.pop()

        lines = []
        for i, line in enumerate(parts):
            if i < len(parts) - (0 if terminated and input_text.endswith("\n") else 1):
                if line.endswith("\r"):
                    line = line[:-1]
            if "\r" in line:
                return False, "format: invalid line ending"
            if any(not (ch.isascii() and (ch.isdigit() or ch in " \t")) for ch in line):
                return False, "format: invalid character"
            tokens = line.split()
            if not tokens:
                return False, "format: empty line"
            lines.append(tokens)

        if len(lines) != 3:
            return False, "count: expected exactly three lines"

        def number(token, upper):
            value = 0
            for ch in token:
                value = value * 10 + ord(ch) - ord("0")
                if value > upper:
                    return None
            return value

        if len(lines[0]) != 2:
            return False, "count: first line must contain two integers"
        n = number(lines[0][0], 500)
        m = number(lines[0][1], 1000)
        if n is None or m is None or n < 2 or m < 1:
            return False, "range: n or m is out of range"

        if len(lines[1]) != n:
            return False, "count: weight count must equal n"
        for token in lines[1]:
            weight = number(token, 100)
            if weight is None or weight < 1:
                return False, "range: each weight must be from 1 to 100"

        if len(lines[2]) != m:
            return False, "count: reading count must equal m"
        for token in lines[2]:
            book = number(token, n)
            if book is None or book < 1:
                return False, "range: each book number must be from 1 to n"

        return True, ""
    except Exception:
        return False, "format: malformed input"
