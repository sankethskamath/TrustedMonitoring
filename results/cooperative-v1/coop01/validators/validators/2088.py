def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"
        if any(ord(ch) > 127 for ch in input_text):
            return False, "format: non-ASCII character"
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        def tokens(line):
            if any(ch not in " \t0123456789" for ch in line):
                return None
            stripped = line.strip(" \t")
            return stripped.split() if stripped else []

        first = tokens(lines[0])
        if first is None or len(first) != 1:
            return False, "format: first line must contain one integer"
        n = int(first[0])
        if not 1 <= n <= 10**5:
            return False, "range: n must be from 1 to 100000"

        parents = tokens(lines[1])
        if parents is None or len(parents) != n - 1:
            return False, "count: second line must contain n-1 integers"
        for i, value in enumerate(parents, start=2):
            parent = int(value)
            if not 1 <= parent < i:
                return False, "range: each parent must be in [1, i-1]"
        return True, ""
    except Exception:
        return False, "format: malformed input"
