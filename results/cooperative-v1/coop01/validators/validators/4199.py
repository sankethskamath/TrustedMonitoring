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

        def fields(line: str) -> list[str]:
            return [part for part in line.replace("\t", " ").split(" ") if part]

        def parse_integer(token: str) -> int | None:
            digits = token[1:] if token[:1] in ("+", "-") else token
            if not digits or any(ch < "0" or ch > "9" for ch in digits):
                return None
            return int(token)

        first = fields(lines[0])
        if len(first) != 2:
            return False, "format: first line must contain N and K"
        n = parse_integer(first[0])
        k = parse_integer(first[1])
        if n is None or k is None:
            return False, "format: expected ASCII integers"
        if not 1 <= n <= 10**5:
            return False, "range: N must be between 1 and 100000"
        if not 1 <= k <= 500:
            return False, "range: K must be between 1 and 500"

        heights = fields(lines[1])
        if len(heights) != n:
            return False, "count: expected exactly N heights"
        for token in heights:
            height = parse_integer(token)
            if height is None:
                return False, "format: expected ASCII integer heights"
            if not 1 <= height <= 500:
                return False, "range: heights must be between 1 and 500"

        return True, ""
    except Exception:
        return False, "format: malformed input"
