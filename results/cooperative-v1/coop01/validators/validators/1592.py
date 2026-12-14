def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"
        if any(ord(ch) > 127 for ch in input_text):
            return False, "alphabet: non-ASCII character"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if not lines or not lines[0]:
            return False, "format: missing task count"

        def valid_line_chars(line: str) -> bool:
            return all(("0" <= ch <= "9") or ch in " \t" for ch in line)

        def is_uint(token: str) -> bool:
            return bool(token) and all("0" <= ch <= "9" for ch in token)

        first = lines[0]
        if not valid_line_chars(first):
            return False, "format: invalid task-count line"
        count_tokens = first.split()
        if len(count_tokens) != 1 or not is_uint(count_tokens[0]):
            return False, "format: expected one task count"
        n = int(count_tokens[0])
        if not 1 <= n <= 10**3:
            return False, "range: task count must be between 1 and 1000"
        if len(lines) != n + 1:
            return False, "count: expected exactly n task lines"

        previous_time = None
        for i, line in enumerate(lines[1:], 1):
            if not valid_line_chars(line):
                return False, f"format: invalid task line {i}"
            tokens = line.split()
            if len(tokens) != 2 or not all(is_uint(token) for token in tokens):
                return False, f"format: task line {i} must contain two integers"

            t, c = map(int, tokens)
            if not (1 <= t <= 10**6 and 1 <= c <= 10**6):
                return False, f"range: task line {i} values must be between 1 and 1000000"
            if previous_time is not None:
                if t == previous_time:
                    return False, "distinctness: task times must be different"
                if t < previous_time:
                    return False, "order: task times must be increasing"
            previous_time = t

        return True, ""
    except Exception:
        return False, "format: malformed input"
