def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text
        if text.endswith("\n"):
            text = text[:-1]
        if not text:
            return False, "format: missing input"

        lines = text.split("\n")
        lines = [line[:-1] if line.endswith("\r") else line for line in lines]

        import re

        integer_line = re.compile(
            r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*",
            re.ASCII,
        )

        def tokens(line):
            if not integer_line.fullmatch(line):
                return None
            return re.split(r"[ \t]+", line.strip(" \t"))

        first = tokens(lines[0])
        if first is None:
            return False, "format: malformed first line"
        if len(first) != 2:
            return False, "count: first line must contain two integers"

        try:
            n, m = map(int, first)
        except (ValueError, OverflowError):
            return False, "range: invalid n or m"
        if not (1 <= n <= 200000 and 1 <= m <= 200000):
            return False, "range: n and m must be between 1 and 200000"

        if len(lines) != m + 2:
            return False, "count: expected one array line and m query lines"

        array = tokens(lines[1])
        if array is None:
            return False, "format: malformed array line"
        if len(array) != n:
            return False, "count: array must contain n integers"
        if any(value not in ("-1", "1", "+1", "01", "+01") for value in array):
            try:
                if any(int(value) not in (-1, 1) for value in array):
                    return False, "alphabet: array values must be -1 or 1"
            except (ValueError, OverflowError):
                return False, "alphabet: array values must be -1 or 1"

        for line in lines[2:]:
            query = tokens(line)
            if query is None:
                return False, "format: malformed query line"
            if len(query) != 2:
                return False, "count: each query must contain two integers"
            try:
                left, right = map(int, query)
            except (ValueError, OverflowError):
                return False, "range: invalid query indices"
            if not (1 <= left <= right <= n):
                return False, "order: query must satisfy 1 <= l <= r <= n"

        return True, ""
    except BaseException:
        return False, "format: malformed input"
