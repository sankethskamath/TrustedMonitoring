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

        first = lines[0].strip(" \t")
        if not first:
            return False, "format: missing room count"
        token = first
        if token[0] in "+-":
            digits = token[1:]
        else:
            digits = token
        if not digits or any(ch < "0" or ch > "9" for ch in digits):
            return False, "format: invalid room count"
        n = int(token)
        if not 2 <= n <= 10**5:
            return False, "range: room count must be between 2 and 100000"

        s = lines[1]
        if len(s) != 2 * n - 2:
            return False, "count: string length must equal 2*n-2"
        for i, ch in enumerate(s):
            if i % 2 == 0:
                if not ("a" <= ch <= "z"):
                    return False, "alphabet: odd positions must be lowercase Latin letters"
            elif not ("A" <= ch <= "Z"):
                return False, "alphabet: even positions must be uppercase Latin letters"

        return True, ""
    except Exception:
        return False, "format: malformed input"
