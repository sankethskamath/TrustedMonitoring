def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        if any(
            not ("0" <= ch <= "9" or ch in " \t\r\n\v\f")
            for ch in input_text
        ):
            return False, "format: expected four ASCII integers"

        tokens = input_text.split()
        if len(tokens) != 4:
            return False, "count: expected exactly four integers"

        values = [int(token) for token in tokens]
        if any(value < 1 or value > 10**8 for value in values):
            return False, "range: each integer must be between 1 and 10^8"

        w1, h1, w2, h2 = values
        if w1 < w2:
            return False, "order: w1 must be at least w2"

        return True, ""
    except Exception:
        return False, "format: malformed input"
