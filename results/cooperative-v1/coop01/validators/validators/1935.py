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
        if len(lines) != 3:
            return False, "format: expected exactly three lines"

        def fields(line: str) -> list[str]:
            stripped = line.strip(" \t")
            return [] if not stripped else __import__("re").split(r"[ \t]+", stripped)

        def parse_integer(token: str) -> int | None:
            if not __import__("re").fullmatch(r"[+-]?[0-9]+", token):
                return None
            try:
                return int(token)
            except ValueError:
                return None

        first = fields(lines[0])
        if len(first) != 2:
            return False, "format: first line must contain two integers"
        n = parse_integer(first[0])
        m = parse_integer(first[1])
        if n is None or m is None:
            return False, "format: invalid integer on first line"
        if not 1 <= n <= 10**6:
            return False, "range: n must be between 1 and 10^6"
        if not 2 <= m <= min(n + 1, 10**4):
            return False, "range: m is outside the allowed range"

        island_tokens = fields(lines[1])
        if len(island_tokens) != m:
            return False, "count: second line must contain exactly m coordinates"
        islands = []
        for token in island_tokens:
            value = parse_integer(token)
            if value is None:
                return False, "format: invalid island coordinate"
            if not 0 <= value <= n:
                return False, "range: island coordinate must be between 0 and n"
            islands.append(value)
        if len(set(islands)) != m:
            return False, "distinctness: island coordinates must be distinct"
        if 0 not in islands or n not in islands:
            return False, "promise: island coordinates must include 0 and n"

        last = fields(lines[2])
        if len(last) != 2:
            return False, "format: third line must contain two integers"
        g = parse_integer(last[0])
        r = parse_integer(last[1])
        if g is None or r is None:
            return False, "format: invalid integer on third line"
        if not 1 <= g <= 1000 or not 1 <= r <= 1000:
            return False, "range: g and r must be between 1 and 1000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
