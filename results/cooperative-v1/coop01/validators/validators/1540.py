def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if any("\r" in line and not line.endswith("\r") for line in lines):
            return False, "format: invalid line ending"
        lines = [line[:-1] if line.endswith("\r") else line for line in lines]

        def fields(line):
            text = line.strip(" \t")
            if not text:
                return None
            parts = text.split()
            if any(not part.isascii() or not part.isdigit() for part in parts):
                return None
            return [int(part) for part in parts]

        if not lines:
            return False, "format: missing header"
        header = fields(lines[0])
        if header is None or len(header) != 3:
            return False, "format: header must contain three integers"

        n, m, k = header
        if not (2 <= n <= 20000 and 1 <= m <= 10 and 1 <= k <= 200000):
            return False, "range: n, m, or k is out of range"
        if len(lines) != 1 + n + k:
            return False, "count: expected n matrix rows and k events"

        participants = [0] * m
        matrix = []
        for i in range(n):
            row = fields(lines[1 + i])
            if row is None or len(row) != m:
                return False, "format: matrix row has incorrect fields"
            if any(value not in (0, 1) for value in row):
                return False, "alphabet: matrix entries must be zero or one"
            matrix.append(row)
            for j, value in enumerate(row):
                participants[j] += value

        if any(count < 2 for count in participants):
            return False, "promise: every chat must contain at least two employees"

        for i in range(k):
            event = fields(lines[1 + n + i])
            if event is None or len(event) != 2:
                return False, "format: event must contain two integers"
            employee, chat = event
            if not (1 <= employee <= n and 1 <= chat <= m):
                return False, "range: event employee or chat is out of range"
            if matrix[employee - 1][chat - 1] != 1:
                return False, "promise: event employee is not in the chat"

        return True, ""
    except Exception:
        return False, "format: malformed input"
