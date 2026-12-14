def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        raw_lines = input_text.split("\n")
        for i in range(len(raw_lines) - 1):
            if raw_lines[i].endswith("\r"):
                raw_lines[i] = raw_lines[i][:-1]
        if input_text.endswith("\n"):
            raw_lines.pop()

        integer = re.compile(r"-?[0-9]+")
        line_pattern = re.compile(r"[ \t]*-?[0-9]+(?:[ \t]+-?[0-9]+)*[ \t]*")

        def fields(line):
            if not line_pattern.fullmatch(line):
                return None
            return integer.findall(line)

        def bounded_int(token):
            negative = token.startswith("-")
            digits = token[1:] if negative else token
            value = 0
            for ch in digits:
                value = min(101, value * 10 + ord(ch) - ord("0"))
            return -value if negative else value

        if len(raw_lines) < 4:
            return False, "format: missing required lines"

        board = []
        for line in raw_lines[:3]:
            tokens = fields(line)
            if tokens is None or len(tokens) != 3:
                return False, "format: each board row must contain three integers"
            board.extend(bounded_int(token) for token in tokens)

        if any(value < 1 or value > 100 for value in board):
            return False, "range: board values must be from 1 to 100"
        if len(set(board)) != 9:
            return False, "distinctness: board values must be distinct"

        n_tokens = fields(raw_lines[3])
        if n_tokens is None or len(n_tokens) != 1:
            return False, "format: N line must contain one integer"
        n = bounded_int(n_tokens[0])
        if not 1 <= n <= 10:
            return False, "range: N must be from 1 to 10"

        if len(raw_lines) != 4 + n:
            return False, "count: expected exactly N number lines"

        chosen = []
        for line in raw_lines[4:]:
            tokens = fields(line)
            if tokens is None or len(tokens) != 1:
                return False, "format: each chosen-number line must contain one integer"
            value = bounded_int(tokens[0])
            if not 1 <= value <= 100:
                return False, "range: chosen numbers must be from 1 to 100"
            chosen.append(value)

        if len(set(chosen)) != n:
            return False, "distinctness: chosen numbers must be distinct"

        return True, ""
    except Exception:
        return False, "format: malformed input"
