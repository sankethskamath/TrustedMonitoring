def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "" and text.endswith("\n"):
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        def parse_line(line: str):
            if any(ch not in " \t+-0123456789" for ch in line):
                return None
            tokens = line.split()
            values = []
            for token in tokens:
                digits = token[1:] if token[:1] in ("+", "-") else token
                if not digits or any(ch < "0" or ch > "9" for ch in digits):
                    return None
                values.append(int(token))
            return values

        header = parse_line(lines[0])
        if header is None or len(header) != 2:
            return False, "format: expected two integers on the first line"
        n, k = header
        if not 1 <= n <= 100_000 or not 1 <= k <= 100_000:
            return False, "range: n and k must be between 1 and 100000"

        colors = parse_line(lines[1])
        if colors is None:
            return False, "format: invalid color list"
        if len(colors) != n:
            return False, "count: expected exactly n colors"
        if any(color < 1 or color > k for color in colors):
            return False, "range: each color must be between 1 and k"

        return True, ""
    except Exception:
        return False, "format: malformed input"
