import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if not lines:
            return False, "format: missing test count"

        if re.fullmatch(r"[ \t]*[0-9]+[ \t]*", lines[0]) is None:
            return False, "format: invalid test count"
        t = int(lines[0].strip())
        if not 1 <= t <= 10**4:
            return False, "range: test count must be between 1 and 10000"
        if len(lines) != t + 1:
            return False, "count: expected exactly t test-case lines"

        for line in lines[1:]:
            match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", line)
            if match is None:
                return False, "format: each test case must contain exactly two integers"
            a, b = map(int, match.groups())
            if not 1 <= a <= 10**9 or not 1 <= b <= 10**9:
                return False, "range: a and b must be between 1 and 1000000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
