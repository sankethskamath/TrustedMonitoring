def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        lines = [line[:-1] if line.endswith("\r") else line for line in lines]

        if len(lines) != 4:
            return False, "format: expected exactly four lines"

        recipe = lines[0]
        if not recipe or len(recipe) > 100:
            return False, "range: recipe length must be between 1 and 100"
        if any(ch not in "BSC" for ch in recipe):
            return False, "alphabet: recipe may contain only B, S, and C"

        def parse_int_line(line, expected_count):
            if any(ch not in " \t0123456789" for ch in line):
                return None
            tokens = line.split()
            if len(tokens) != expected_count:
                return None
            if any(not token.isascii() or not token.isdigit() for token in tokens):
                return None
            return [int(token) for token in tokens]

        stock = parse_int_line(lines[1], 3)
        if stock is None:
            return False, "format: second line must contain three integers"
        if any(value < 1 or value > 100 for value in stock):
            return False, "range: ingredient counts must be between 1 and 100"

        prices = parse_int_line(lines[2], 3)
        if prices is None:
            return False, "format: third line must contain three integers"
        if any(value < 1 or value > 100 for value in prices):
            return False, "range: prices must be between 1 and 100"

        money = parse_int_line(lines[3], 1)
        if money is None:
            return False, "format: fourth line must contain one integer"
        if not 1 <= money[0] <= 10**12:
            return False, "range: rubles must be between 1 and 10^12"

        return True, ""
    except Exception:
        return False, "format: malformed input"
