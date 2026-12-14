import re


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
        if not lines or any(line == "" for line in lines):
            return False, "format: missing or blank line"

        def fields(line: str) -> list[str] | None:
            stripped = line.strip(" \t")
            if not stripped:
                return None
            parts = re.split(r"[ \t]+", stripped)
            if any(re.fullmatch(r"[0-9]+", part) is None for part in parts):
                return None
            return parts

        first = fields(lines[0])
        if first is None or len(first) != 1:
            return False, "format: first line must contain one integer"
        q = int(first[0])
        if not 1 <= q <= 1000:
            return False, "range: q must be between 1 and 1000"
        if len(lines) != q + 1:
            return False, "count: expected exactly q query lines"

        for i, line in enumerate(lines[1:], 1):
            parts = fields(line)
            if parts is None or len(parts) != 2:
                return False, f"format: query line {i} must contain two integers"
            l, r = map(int, parts)
            if not (1 <= l <= r <= 10**9):
                return False, f"range: invalid l and r on query line {i}"

        return True, ""
    except Exception:
        return False, "format: malformed input"
