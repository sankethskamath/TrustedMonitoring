def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")

        if not lines or re.fullmatch(r"[ \t]*[0-9]+[ \t]*", lines[0]) is None:
            return False, "format: expected test-case count on the first line"

        t = int(lines[0].strip(" \t"))
        if not 1 <= t <= 100:
            return False, "range: test-case count must be from 1 to 100"
        if len(lines) != t + 1:
            return False, "count: expected exactly one line per test case"

        pattern = re.compile(r"[ \t]*[0-9]+[ \t]+[0-9]+[ \t]*")
        for line in lines[1:]:
            if pattern.fullmatch(line) is None:
                return False, "format: each test case must contain two integers"
            n, k = map(int, line.split())
            if not 1 <= n <= 10**9 or not 1 <= k <= 10**9:
                return False, "range: n and k must be from 1 to 10^9"

        return True, ""
    except Exception:
        return False, "format: malformed input"
