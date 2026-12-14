def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if not lines or any(not line for line in lines):
            return False, "format: missing or blank line"

        def parse_line(line: str, count: int):
            import re
            if not re.fullmatch(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+){" + str(count - 1) + r"}[ \t]*", line):
                return None
            return [int(token) for token in re.findall(r"[+-]?[0-9]+", line)]

        header = parse_line(lines[0], 2)
        if header is None:
            return False, "format: expected N T"
        n, t = header
        if not 1 <= n <= 100:
            return False, "range: N must be between 1 and 100"
        if not 1 <= t <= 1000:
            return False, "range: T must be between 1 and 1000"
        if len(lines) != n + 1:
            return False, "count: expected exactly N route lines"

        seen = set()
        for i, line in enumerate(lines[1:], 1):
            pair = parse_line(line, 2)
            if pair is None:
                return False, f"format: route line {i} must contain two integers"
            c, time = pair
            if not 1 <= c <= 1000 or not 1 <= time <= 1000:
                return False, f"range: route line {i} values must be between 1 and 1000"
            if (c, time) in seen:
                return False, "distinctness: route pairs must be distinct"
            seen.add((c, time))

        return True, ""
    except Exception:
        return False, "format: malformed input"
