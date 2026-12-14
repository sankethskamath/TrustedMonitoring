def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str) or not input_text.isascii():
            return False, "format: expected ASCII input"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]

        if any(ch not in "0123456789 \t\n+-" for ch in text):
            return False, "format: invalid character"

        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        def parse_integer(token: str) -> int:
            digits = token[1:] if token[:1] in ("+", "-") else token
            if not digits or any(ch < "0" or ch > "9" for ch in digits):
                raise ValueError
            return int(token)

        first = lines[0].split()
        if len(first) != 2:
            return False, "format: first line must contain two integers"
        n, k = (parse_integer(token) for token in first)
        if not 1 <= n <= 10**5 or not 1 <= k <= 10**9:
            return False, "range: n or k is out of bounds"

        weights = lines[1].split()
        if len(weights) != n:
            return False, "count: expected n pebble counts"
        for token in weights:
            w = parse_integer(token)
            if not 1 <= w <= 10**4:
                return False, "range: pebble count is out of bounds"

        return True, ""
    except Exception:
        return False, "format: malformed input"
