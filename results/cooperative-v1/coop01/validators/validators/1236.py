def validate(input_text: str) -> tuple[bool, str]:
    try:
        import re

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: unexpected carriage return"
        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        pattern = re.compile(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*")
        if any(pattern.fullmatch(line) is None for line in lines):
            return False, "format: expected space-separated ASCII integers"

        def bounded_value(token: str, limit: int) -> int | None:
            digits = token.lstrip("0") or "0"
            if len(digits) > len(str(limit)):
                return None
            value = int(digits)
            return value if value <= limit else None

        first = lines[0].split()
        if len(first) != 2:
            return False, "count: expected n and k"

        n = bounded_value(first[0], 200_000)
        k = bounded_value(first[1], 200_000)
        if n is None or n < 1 or k is None or k < 1:
            return False, "range: n and k must be between 1 and 200000"
        if k > n:
            return False, "range: k must not exceed n"

        populations = lines[1].split()
        if len(populations) != n:
            return False, "count: expected n population values"

        for token in populations:
            value = bounded_value(token, 1_000_000)
            if value is None or value < 1:
                return False, "range: populations must be between 1 and 1000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
