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

        def tokens(line):
            if re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", line) is None:
                return None
            return line.split()

        first = tokens(lines[0]) if lines else None
        if first is None or len(first) != 1:
            return False, "format: expected test-case count"

        try:
            t = int(first[0])
        except ValueError:
            return False, "range: invalid test-case count"
        if not 1 <= t <= 5:
            return False, "range: test-case count must be from 1 to 5"
        if len(lines) != 1 + 2 * t:
            return False, "count: expected exactly two lines per test case"

        for case in range(t):
            header = tokens(lines[1 + 2 * case])
            if header is None or len(header) != 2:
                return False, "format: expected n and x"
            try:
                n, x = map(int, header)
            except ValueError:
                return False, "range: invalid n or x"
            if not 1 <= n <= 100 or not 1 <= x <= 100:
                return False, "range: n and x must be from 1 to 100"

            places = tokens(lines[2 + 2 * case])
            if places is None or len(places) != n:
                return False, "count: expected exactly n places"
            try:
                values = list(map(int, places))
            except ValueError:
                return False, "range: invalid place"
            if any(not 1 <= value <= 100 for value in values):
                return False, "range: places must be from 1 to 100"

        return True, ""
    except Exception:
        return False, "format: malformed input"


import re
