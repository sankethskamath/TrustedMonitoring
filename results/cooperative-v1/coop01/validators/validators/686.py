def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        lines = [line[:-1] if line.endswith("\r") else line for line in lines]

        if not lines:
            return False, "format: missing test count"

        integer = re.fullmatch(r"[ \t]*([+-]?[0-9]+)[ \t]*", lines[0])
        if integer is None:
            return False, "format: invalid test count"

        def parse(token: str):
            digits = token.lstrip("+-").lstrip("0")
            if len(digits) > 19:
                return None
            try:
                return int(token)
            except ValueError:
                return None

        t = parse(integer.group(1))
        if t is None or not 1 <= t <= 1000:
            return False, "range: test count must be between 1 and 1000"
        if len(lines) != t + 1:
            return False, "count: expected exactly t test-case lines"

        case_pattern = re.compile(
            r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*"
        )
        for i, line in enumerate(lines[1:], 1):
            match = case_pattern.fullmatch(line)
            if match is None:
                return False, f"format: invalid test-case line {i}"
            x = parse(match.group(1))
            y = parse(match.group(2))
            if x is None or y is None:
                return False, f"range: integer out of range on test-case line {i}"
            if not (1 <= y < x <= 10**18):
                return False, f"range: invalid x,y on test-case line {i}"

        return True, ""
    except Exception:
        return False, "format: malformed input"
