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

        def tokens_from_line(line: str):
            if not line or any(ch != " " and not ("0" <= ch <= "9") for ch in line):
                return None
            return line.split()

        first = tokens_from_line(lines[0])
        second = tokens_from_line(lines[1])
        if first is None or len(first) != 2:
            return False, "format: first line must contain two integers"
        if second is None or not second:
            return False, "format: second line must contain array elements"

        def within(token: str, low: int, high: int) -> bool:
            if not token or any(ch < "0" or ch > "9" for ch in token):
                return False
            normalized = token.lstrip("0") or "0"
            bound = str(high)
            return (len(normalized) < len(bound)
                    or (len(normalized) == len(bound) and normalized <= bound)) and normalized != "0" or low == 0 and normalized == "0"

        if not within(first[0], 1, 100000) or not within(first[1], 1, 100000):
            return False, "range: n and k must be between 1 and 100000"
        n = int(first[0].lstrip("0") or "0")
        if len(second) != n:
            return False, "count: expected exactly n array elements"
        if any(not within(token, 1, 1000000000) for token in second):
            return False, "range: array elements must be between 1 and 1000000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
