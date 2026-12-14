import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")
        if len(lines) != 3:
            return False, "format: expected exactly three lines"

        def fields(line: str, pattern: str, count: int):
            if not re.fullmatch(pattern, line):
                return None
            return re.split(r"[ \t]+", line.strip(" \t"))

        strings = fields(lines[0], r"[ \t]*[a-z]+[ \t]+[a-z]+[ \t]*", 2)
        if strings is None:
            return False, "format: expected two lowercase strings"
        s, t = strings

        numbers = fields(lines[1], r"[ \t]*[0-9]+[ \t]+[0-9]+[ \t]*", 2)
        if numbers is None:
            return False, "format: expected two ASCII integers"
        a, b = map(int, numbers)

        if not re.fullmatch(r"[a-z]+", lines[2]):
            return False, "format: expected one lowercase string"
        u = lines[2]

        if not (1 <= len(s) <= 10 and 1 <= len(t) <= 10):
            return False, "range: string lengths must be from 1 to 10"
        if s == t:
            return False, "distinctness: S and T must differ"
        if u != s and u != t:
            return False, "promise: U must equal S or T"
        if not (1 <= a <= 10 and 1 <= b <= 10):
            return False, "range: A and B must be from 1 to 10"

        return True, ""
    except Exception:
        return False, "format: malformed input"
