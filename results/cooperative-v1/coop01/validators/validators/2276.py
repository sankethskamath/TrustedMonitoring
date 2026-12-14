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

        def is_integer(token: str) -> bool:
            if not token:
                return False
            start = 1 if token[0] in "+-" else 0
            return start < len(token) and all("0" <= ch <= "9" for ch in token[start:])

        for line in (lines[0], lines[2]):
            if any(ch not in " \t+-0123456789" for ch in line):
                return False, "format: invalid integer line"

        first = lines[0].split()
        if len(first) != 1 or not is_integer(first[0]):
            return False, "format: expected one integer on the first line"
        n = int(first[0])
        if not 1 <= n <= 100:
            return False, "range: n must be between 1 and 100"

        s = lines[1]
        if len(s) != n:
            return False, "count: string length must equal n"
        if any(ch not in "01" for ch in s):
            return False, "alphabet: string must contain only 0 and 1"

        values = lines[2].split()
        if len(values) != n:
            return False, "count: expected n array values"
        for token in values:
            if not is_integer(token):
                return False, "format: invalid array integer"
            value = int(token)
            if not 1 <= value <= 10**9:
                return False, "range: array values must be between 1 and 10^9"

        return True, ""
    except Exception:
        return False, "format: malformed input"
