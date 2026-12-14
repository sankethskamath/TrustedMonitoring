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
        if len(lines) != 3:
            return False, "format: expected exactly three lines"

        def parse_line(line: str, expected: int):
            if not re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", line):
                return None
            tokens = line.split()
            if len(tokens) != expected:
                return None
            try:
                return [int(token) for token in tokens]
            except ValueError:
                return None

        first = parse_line(lines[0], 2)
        if first is None:
            return False, "format: first line must contain exactly two ASCII integers"
        n, m = first
        if not (1 <= n <= 50 and 1 <= m <= 50):
            return False, "range: n and m must be between 1 and 50"

        likes = parse_line(lines[1], n)
        if likes is None:
            return False, "format: second line must contain exactly n ASCII integers"
        if any(value not in (0, 1) for value in likes):
            return False, "range: each preference must be 0 or 1"
        if not any(likes):
            return False, "promise: at least one picture must be liked"

        weights = parse_line(lines[2], n)
        if weights is None:
            return False, "format: third line must contain exactly n ASCII integers"
        if any(not 1 <= weight <= 50 for weight in weights):
            return False, "range: each initial weight must be between 1 and 50"

        return True, ""
    except Exception:
        return False, "format: malformed input"
