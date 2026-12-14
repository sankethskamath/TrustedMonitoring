def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if not lines:
            return False, "format: missing dimensions"

        dimension_line = lines[0]
        if any(ch not in " \t" and not ("0" <= ch <= "9") for ch in dimension_line):
            return False, "format: invalid character in dimensions"
        fields = dimension_line.replace("\t", " ").split()
        if len(fields) != 2:
            return False, "format: expected two dimensions"

        n, m = int(fields[0]), int(fields[1])
        if not (3 <= n <= 1000 and 3 <= m <= 1000):
            return False, "range: dimensions must be between 3 and 1000"
        if len(lines) != n + 1:
            return False, "count: expected exactly n grid rows"

        for i, row in enumerate(lines[1:], 1):
            if len(row) != m:
                return False, f"format: row {i} must contain exactly m characters"
            if any(ch not in ".#" for ch in row):
                return False, f"alphabet: invalid character in row {i}"

        return True, ""
    except Exception:
        return False, "format: malformed input"
