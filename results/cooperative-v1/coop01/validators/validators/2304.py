def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"
        input_text.encode("ascii")
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        def tokens(line: str) -> list[str]:
            line = line.strip(" \t")
            return re.split(r"[ \t]+", line) if line else []

        if not lines:
            return False, "format: missing header"
        header = tokens(lines[0])
        if len(header) != 2 or any(
            re.fullmatch(r"[+-]?[0-9]+", token) is None for token in header
        ):
            return False, "format: expected N M"

        n, m = map(int, header)
        if not 1 <= n <= 100_000 or not 0 <= m <= 200_000:
            return False, "range: N or M out of bounds"
        if len(lines) != m + 1:
            return False, "count: expected exactly M records"

        seen = set()
        for i, line in enumerate(lines[1:], 1):
            row = tokens(line)
            if len(row) != 3 or any(
                re.fullmatch(r"[+-]?[0-9]+", token) is None for token in row
            ):
                return False, f"format: invalid record {i}"
            left, right, distance = map(int, row)
            if not (1 <= left <= n and 1 <= right <= n and 0 <= distance <= 10_000):
                return False, f"range: record {i} out of bounds"
            if left == right:
                return False, f"structure: record {i} has identical endpoints"
            pair = (min(left, right), max(left, right))
            if pair in seen:
                return False, f"distinctness: repeated endpoint pair in record {i}"
            seen.add(pair)

        return True, ""
    except Exception:
        return False, "format: malformed input"
