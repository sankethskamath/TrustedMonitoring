import re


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

        def parse_line(line):
            if not re.fullmatch(
                r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*", line
            ):
                return None
            tokens = re.split(r"[ \t]+", line.strip(" \t"))
            values = []
            for token in tokens:
                negative = token.startswith("-")
                digits = token[1:] if token[:1] in "+-" else token
                digits = digits.lstrip("0") or "0"
                if negative and digits != "0":
                    values.append(-1)
                elif len(digits) > 19:
                    values.append(10**19)
                else:
                    values.append(int(digits))
            return values

        if not lines:
            return False, "format: missing test count"

        first = parse_line(lines[0])
        if first is None or len(first) != 1:
            return False, "format: expected one integer on the first line"
        t = first[0]
        if not 1 <= t <= 100:
            return False, "range: test count must be between 1 and 100"

        pos = 1
        for _ in range(t):
            if pos >= len(lines):
                return False, "format: missing test case header"
            header = parse_line(lines[pos])
            pos += 1
            if header is None or len(header) != 3:
                return False, "format: each test case header needs three integers"

            a, b, q = header
            if not 1 <= a <= 200 or not 1 <= b <= 200:
                return False, "range: a and b must be between 1 and 200"
            if not 1 <= q <= 500:
                return False, "range: q must be between 1 and 500"

            for _ in range(q):
                if pos >= len(lines):
                    return False, "format: missing query line"
                query = parse_line(lines[pos])
                pos += 1
                if query is None or len(query) != 2:
                    return False, "format: each query needs two integers"
                l, r = query
                if not 1 <= l <= r <= 10**18:
                    return False, "range: query must satisfy 1 <= l <= r <= 10^18"

        if pos != len(lines):
            return False, "format: extra input lines"
        return True, ""
    except Exception:
        return False, "format: malformed input"
