def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    try:
        text = input_text.replace("\r\n", "\n")
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        if len(lines) < 1:
            return False, "format: missing input"
        if any(re.fullmatch(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*", line) is None
               for line in lines):
            return False, "format: malformed line"

        header = re.findall(r"[+-]?[0-9]+", lines[0])
        if len(header) != 4:
            return False, "format: header must contain four integers"

        try:
            n, a, b, c = map(int, header)
            lengths = [int(re.search(r"[+-]?[0-9]+", line).group()) for line in lines[1:]]
        except (ValueError, OverflowError):
            return False, "range: integer is too large"

        if n < 3 or n > 8:
            return False, "range: N must be between 3 and 8"
        if len(lines) != n + 1:
            return False, "count: expected one length per bamboo"
        if not (1 <= c < b < a <= 1000):
            return False, "order: require 1 <= C < B < A <= 1000"
        if any(length < 1 or length > 1000 for length in lengths):
            return False, "range: bamboo lengths must be between 1 and 1000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
