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

        tokens_by_line = []
        for line in lines:
            if any(
                ch not in " \t" and not ("0" <= ch <= "9")
                for ch in line
            ):
                return False, "format: expected ASCII integers separated by whitespace"
            tokens = line.split()
            tokens_by_line.append(tokens)

        if len(tokens_by_line[0]) != 2 or len(tokens_by_line[1]) != 4:
            return False, "format: expected two integers on line one and four on line two"

        values = []
        for token in tokens_by_line[0] + tokens_by_line[1]:
            # Discard leading zeroes before conversion, avoiding limits on
            # converting arbitrarily long integer strings.
            compact = token.lstrip("0") or "0"
            if len(compact) > 6:
                values.append(None)
            else:
                values.append(int(compact))

        hh, mm, h, d, c, n = values
        if hh is None or not 0 <= hh <= 23:
            return False, "range: hh must be between 00 and 23"
        if mm is None or not 0 <= mm <= 59:
            return False, "range: mm must be between 00 and 59"
        if h is None or not 1 <= h <= 100000:
            return False, "range: H must be between 1 and 100000"
        if d is None or not 1 <= d <= 100:
            return False, "range: D must be between 1 and 100"
        if c is None or not 1 <= c <= 100:
            return False, "range: C must be between 1 and 100"
        if n is None or not 1 <= n <= 100:
            return False, "range: N must be between 1 and 100"

        return True, ""
    except Exception:
        return False, "format: malformed input"
