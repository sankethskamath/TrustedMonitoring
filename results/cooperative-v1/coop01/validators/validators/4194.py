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

        def tokens(line: str) -> list[str] | None:
            if any(ch not in " \t" and not ("0" <= ch <= "9") for ch in line):
                return None
            stripped = line.strip(" \t")
            return stripped.split() if stripped else []

        first = tokens(lines[0])
        second = tokens(lines[1])
        if first is None or second is None:
            return False, "format: expected ASCII integers separated by spaces or tabs"
        if len(first) != 2:
            return False, "count: first line must contain exactly N and M"
        if any(not token.isascii() or not token.isdigit() for token in first):
            return False, "format: N and M must be ASCII integers"

        n, m = map(int, first)
        if not 1 <= n <= 10**6:
            return False, "range: N must be between 1 and 1000000"
        if not 1 <= m <= 10**4:
            return False, "range: M must be between 1 and 10000"

        if second is None:
            return False, "format: invalid assignment list"
        if len(second) != m:
            return False, "count: assignment list must contain exactly M values"
        for token in second:
            if not token.isascii() or not token.isdigit():
                return False, "format: assignment durations must be ASCII integers"
            if not 1 <= int(token) <= 10**4:
                return False, "range: each assignment duration must be between 1 and 10000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
