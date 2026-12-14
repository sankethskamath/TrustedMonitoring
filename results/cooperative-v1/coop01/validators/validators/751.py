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

        token_line = re.compile(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*")
        if any(not token_line.fullmatch(line) for line in lines):
            return False, "format: expected ASCII integers separated by spaces"

        first = re.findall(r"[+-]?[0-9]+", lines[0])
        second = re.findall(r"[+-]?[0-9]+", lines[1])
        if len(first) != 2:
            return False, "count: first line must contain two integers"
        n, m = map(int, first)
        if not (1 <= n <= 100 and 1 <= m <= 100):
            return False, "range: n and m must be between 1 and 100"
        if len(second) != n:
            return False, "count: expected n group sizes"

        for token in second:
            a = int(token)
            if not (1 <= a <= m):
                return False, "range: group sizes must be between 1 and m"

        return True, ""
    except Exception:
        return False, "format: malformed input"
