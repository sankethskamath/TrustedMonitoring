def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")

        def parse_line(line: str):
            import re

            if re.fullmatch(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*", line) is None:
                return None
            return re.findall(r"[+-]?[0-9]+", line)

        first = parse_line(lines[0])
        if first is None or len(first) != 1:
            return False, "format: first line must contain one integer"

        try:
            t = int(first[0])
        except ValueError:
            return False, "range: testcase count is out of range"

        if not 1 <= t <= 10**3:
            return False, "range: testcase count must be from 1 to 1000"
        if len(lines) != t + 1:
            return False, "count: expected exactly one line per testcase"

        for i in range(1, t + 1):
            fields = parse_line(lines[i])
            if fields is None or len(fields) != 4:
                return False, f"format: testcase {i} must contain four integers"

            try:
                n, x, y, d = map(int, fields)
            except ValueError:
                return False, f"range: testcase {i} contains an out-of-range integer"

            if not 1 <= n <= 10**9 or not 1 <= d <= 10**9:
                return False, f"range: testcase {i} has invalid n or d"
            if not 1 <= x <= n or not 1 <= y <= n:
                return False, f"range: testcase {i} has x or y outside the book"

        return True, ""
    except Exception:
        return False, "format: malformed input"
