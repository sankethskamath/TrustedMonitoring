def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        integer_line = re.compile(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*")
        if any(not integer_line.fullmatch(line) for line in lines):
            return False, "format: expected ASCII integers separated by spaces"

        first = re.findall(r"[+-]?[0-9]+", lines[0])
        if len(first) != 2:
            return False, "count: first line must contain exactly two integers"
        n, r = map(int, first)
        if not 1 <= n <= 1000 or not 1 <= r <= 1000:
            return False, "range: n and r must be between 1 and 1000"

        xs = re.findall(r"[+-]?[0-9]+", lines[1])
        if len(xs) != n:
            return False, "count: second line must contain exactly n integers"
        if any(not 1 <= int(x) <= 1000 for x in xs):
            return False, "range: each x-coordinate must be between 1 and 1000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
