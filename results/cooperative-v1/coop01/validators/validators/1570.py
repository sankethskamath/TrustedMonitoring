def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text
        if text.endswith("\n"):
            text = text[:-1]
            if text.endswith("\r"):
                text = text[:-1]

        if "\n" in text or "\r" in text:
            return False, "format: expected exactly one input line"
        if any(ch not in "0123456789 \t" for ch in text):
            return False, "format: expected ASCII integers separated by whitespace"

        tokens = text.split()
        if len(tokens) != 3:
            return False, "count: expected exactly three integers"

        values = []
        for token in tokens:
            digits = token.lstrip("0") or "0"
            values.append(digits)

        k, n, w = values
        if not (1 <= len(k) <= 4 and (len(k) < 4 or k <= "1000")):
            return False, "range: k must be between 1 and 1000"
        if not (len(n) <= 10 and (len(n) < 10 or n <= "1000000000")):
            return False, "range: n must be between 0 and 1000000000"
        if not (1 <= len(w) <= 4 and (len(w) < 4 or w <= "1000")):
            return False, "range: w must be between 1 and 1000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
