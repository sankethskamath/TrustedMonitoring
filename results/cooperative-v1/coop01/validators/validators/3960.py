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

        def tokens_on(line: str) -> list[str]:
            return [token for token in line.strip(" \t").replace("\t", " ").split(" ") if token]

        def parse_integer(token: str, lo: int, hi: int) -> tuple[int | None, str]:
            if not token:
                return None, "format"
            pos = 0
            negative = False
            if token[0] in "+-":
                negative = token[0] == "-"
                pos = 1
            if pos == len(token):
                return None, "format"
            digits = token[pos:]
            if any(ch < "0" or ch > "9" for ch in digits):
                return None, "format"
            significant = digits.lstrip("0") or "0"
            if len(significant) > 10:
                return None, "range"
            magnitude = int(significant)
            value = -magnitude if negative else magnitude
            if value < lo or value > hi:
                return None, "range"
            return value, ""

        first = tokens_on(lines[0])
        if len(first) != 1:
            return False, "count: first line must contain one integer"
        n, err = parse_integer(first[0], 2, 100000)
        if err:
            return False, f"{err}: n must be between 2 and 100000"

        values = tokens_on(lines[1])
        if len(values) != n:
            return False, f"count: expected {n} array elements"

        for token in values:
            _, err = parse_integer(token, -1000000000, 1000000000)
            if err:
                return False, f"{err}: array element outside the allowed range"

        return True, ""
    except Exception:
        return False, "format: malformed input"
