import re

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
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        int_re = re.compile(r"[+-]?[0-9]+")

        def fields(line):
            stripped = line.strip(" \t")
            if not stripped:
                return []
            return re.split(r"[ \t]+", stripped)

        first = fields(lines[0])
        if len(first) != 1 or int_re.fullmatch(first[0]) is None:
            return False, "format: expected one integer on the first line"

        n = int(first[0])
        if not 1 <= n <= 100:
            return False, "range: N must be between 1 and 100"

        heights = fields(lines[1])
        if len(heights) != n:
            return False, "count: expected exactly N heights"
        if any(int_re.fullmatch(x) is None for x in heights):
            return False, "format: heights must be integers"

        if any(not 0 <= int(x) <= 100 for x in heights):
            return False, "range: heights must be between 0 and 100"

        return True, ""
    except Exception:
        return False, "format: malformed input"
