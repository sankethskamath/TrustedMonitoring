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
        if len(lines) != 3:
            return False, "format: expected exactly three lines"

        def tokens(line):
            stripped = line.strip(" \t")
            if not stripped:
                return []
            return stripped.split() if any(c not in " \t" for c in stripped) else []

        def valid_integer(token):
            return bool(token) and all("0" <= c <= "9" for c in token)

        first = tokens(lines[0])
        if len(first) != 2 or not all(valid_integer(x) for x in first):
            return False, "format: first line must contain two integers"
        n, m = map(int, first)
        if not (1 <= n <= 10**5 and 1 <= m <= 10**5):
            return False, "range: n and m must be from 1 to 100000"

        a = tokens(lines[1])
        if len(a) != n:
            return False, "count: expected n chest integers"
        b = tokens(lines[2])
        if len(b) != m:
            return False, "count: expected m key integers"

        for token in a + b:
            if not valid_integer(token):
                return False, "format: expected nonnegative ASCII integers"
            value = int(token)
            if not 1 <= value <= 10**9:
                return False, "range: chest and key integers must be from 1 to 1000000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
