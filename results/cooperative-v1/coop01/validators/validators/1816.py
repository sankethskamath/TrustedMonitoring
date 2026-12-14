def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        parts = input_text.split("\n")
        if input_text.endswith("\n"):
            parts.pop()
        if len(parts) != 2:
            return False, "format: expected exactly two lines"

        lines = []
        for line in parts:
            if line.endswith("\r"):
                line = line[:-1]
            if "\r" in line:
                return False, "format: invalid line ending"
            lines.append(line)

        first = lines[0].strip(" \t")
        if not first or any(c < "0" or c > "9" for c in first):
            return False, "format: n must be an ASCII integer"
        n = int(first)
        if not 1 <= n <= 200000:
            return False, "range: n must be between 1 and 200000"

        second = lines[1].strip(" \t")
        if not second:
            return False, "count: expected n fragment values"
        values = second.split()
        if any(not value or any(c < "0" or c > "9" for c in value) for value in values):
            return False, "format: fragment values must be ASCII integers"
        if len(values) != n:
            return False, "count: expected exactly n fragment values"

        seen = set()
        for token in values:
            value = int(token)
            if not 1 <= value <= n:
                return False, "range: fragment value must be between 1 and n"
            if value in seen:
                return False, "distinctness: fragment values must be different"
            seen.add(value)

        return True, ""
    except Exception:
        return False, "format: malformed input"
