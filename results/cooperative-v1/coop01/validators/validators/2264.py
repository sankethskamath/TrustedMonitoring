def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if not lines:
            return False, "format: missing test case count"

        def parse_line(line: str, expected: int):
            if not re.fullmatch(
                r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*",
                line,
            ):
                return None, "format: malformed integer line"
            tokens = line.split()
            if len(tokens) != expected:
                return None, "format: incorrect number of fields"
            try:
                return [int(token) for token in tokens], ""
            except ValueError:
                return None, "range: integer is out of range"

        values, error = parse_line(lines[0], 1)
        if error:
            return False, error
        t = values[0]
        if not 1 <= t <= 100:
            return False, "range: test case count must be between 1 and 100"

        index = 1
        total_n = 0
        for _ in range(t):
            if index >= len(lines):
                return False, "count: missing test case"
            values, error = parse_line(lines[index], 1)
            if error:
                return False, error
            n = values[0]
            if not 1 <= n <= 10**5:
                return False, "range: n must be between 1 and 100000"
            total_n += n
            if total_n > 10**5:
                return False, "count: sum of n exceeds 100000"
            index += 1

            if len(lines) - index < n:
                return False, "count: missing segment descriptions"
            for _ in range(n):
                values, error = parse_line(lines[index], 2)
                if error:
                    return False, error
                left, right = values
                if not (1 <= left <= right <= 10**9):
                    return False, "range: segment endpoints must satisfy 1 <= l <= r <= 1000000000"
                index += 1

        if index != len(lines):
            return False, "count: extra input lines"
        return True, ""
    except Exception:
        return False, "format: malformed input"
