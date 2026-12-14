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

        if not lines[0].isascii() or not lines[0].isdigit():
            return False, "format: first line must be an ASCII integer"
        n = int(lines[0])
        if not 1 <= n <= 500:
            return False, "range: n must be between 1 and 500"

        second = lines[1]
        if not second or any(ch not in "0123456789 \t" for ch in second):
            return False, "format: second line must contain space-separated ASCII integers"
        tokens = second.split()
        if len(tokens) != n:
            return False, "count: expected exactly n integers on the second line"

        for token in tokens:
            if not token.isascii() or not token.isdigit():
                return False, "format: invalid integer"
            value = int(token)
            if not 1 <= value <= 10**9:
                return False, "range: each a_i must be between 1 and 10^9"

        return True, ""
    except Exception:
        return False, "format: malformed input"
