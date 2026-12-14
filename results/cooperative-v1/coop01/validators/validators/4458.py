def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        for i in range(len(lines) - 1):
            if lines[i].endswith("\r"):
                lines[i] = lines[i][:-1]

        import re

        if re.fullmatch(r"[ \t]*[0-9]+[ \t]*", lines[0]) is None:
            return False, "format: N must be an ASCII integer"

        def parse_bounded(token: str, limit: int):
            value = 0
            for char in token:
                digit = ord(char) - ord("0")
                if value > (limit - digit) // 10:
                    return None
                value = value * 10 + digit
            return value

        n_token = lines[0].strip(" \t")
        n = parse_bounded(n_token, 200000)
        if n is None or n < 1:
            return False, "range: N must be between 1 and 200000"

        if re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", lines[1]) is None:
            return False, "format: expected ASCII integers on the second line"

        tokens = lines[1].split()
        if len(tokens) != n:
            return False, "count: expected exactly N permutation values"

        seen = bytearray(n + 1)
        minimum = n + 1
        for token in tokens:
            value = parse_bounded(token, n)
            if value is None or value < 1:
                return False, "range: permutation values must be between 1 and N"
            if seen[value]:
                return False, "distinctness: permutation values must be distinct"
            seen[value] = 1
            if value <= minimum:
                minimum = value

        return True, ""
    except Exception:
        return False, "format: malformed input"
