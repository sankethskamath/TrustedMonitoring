def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        for i, line in enumerate(lines):
            if line.endswith("\r"):
                lines[i] = line[:-1]
            if "\r" in lines[i]:
                return False, "format: unexpected carriage return"

        pattern = r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*"
        if any(re.fullmatch(pattern, line) is None for line in lines):
            return False, "format: expected ASCII integers separated by horizontal whitespace"

        first = lines[0].split()
        if len(first) != 2:
            return False, "count: first line must contain exactly two integers"

        n, k = map(int, first)
        if not (1 <= k <= n <= 5000):
            return False, "range: require 1 <= k <= n <= 5000"

        values = lines[1].split()
        if len(values) != n:
            return False, "count: second line must contain exactly n integers"

        if any(not 1 <= int(value) <= 5000 for value in values):
            return False, "range: temperatures must be between 1 and 5000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
