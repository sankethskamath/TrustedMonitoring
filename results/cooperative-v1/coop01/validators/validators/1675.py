def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        if not isinstance(input_text, str) or not input_text.isascii():
            return False, "format: input must contain ASCII characters"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if not lines:
            return False, "format: missing input"

        first = re.fullmatch(r"[ \t]*([0-9]+)[ \t]*", lines[0])
        if first is None:
            return False, "format: first line must contain one integer"

        n_digits = first.group(1).lstrip("0") or "0"
        if len(n_digits) > 6:
            return False, "range: n must be between 2 and 100000"
        n = int(n_digits)
        if not 2 <= n <= 100000:
            return False, "range: n must be between 2 and 100000"

        if len(lines) != n + 1:
            return False, "count: expected exactly n team lines"

        pair_re = re.compile(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*")
        for i, line in enumerate(lines[1:], 1):
            match = pair_re.fullmatch(line)
            if match is None:
                return False, f"format: malformed team line {i}"

            values = []
            for token in match.groups():
                digits = token.lstrip("0") or "0"
                if len(digits) > 6:
                    return False, f"range: color on team line {i} is outside 1..100000"
                values.append(int(digits))

            x, y = values
            if not (1 <= x <= 100000 and 1 <= y <= 100000):
                return False, f"range: color on team line {i} is outside 1..100000"
            if x == y:
                return False, f"distinctness: kit colors must differ on team line {i}"

        return True, ""
    except Exception:
        return False, "format: malformed input"
