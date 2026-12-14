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

        for line in lines:
            if any(ch not in " \t" and not ("0" <= ch <= "9") and ch not in "+-" for ch in line):
                return False, "format: invalid character"

        def is_integer(token: str) -> bool:
            if not token:
                return False
            digits = token[1:] if token[0] in "+-" else token
            return bool(digits) and all("0" <= ch <= "9" for ch in digits)

        first = lines[0].split()
        if len(first) != 1 or not is_integer(first[0]):
            return False, "format: first line must contain one integer"
        n = int(first[0])
        if not 1 <= n <= 200_000:
            return False, "range: n must be between 1 and 200000"

        values = lines[1].split()
        if len(values) != n:
            return False, "count: expected n integers on the second line"
        for token in values:
            if not is_integer(token):
                return False, "format: invalid integer"
            value = int(token)
            if value == 0:
                return False, "promise: elements must be non-zero"
            if not -1_000_000_000 <= value <= 1_000_000_000:
                return False, "range: element out of bounds"

        return True, ""
    except Exception:
        return False, "format: malformed input"
