def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    import re

    pattern = re.compile(r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*")

    def parse_line(line):
        match = pattern.fullmatch(line)
        if match is None:
            return None
        values = []
        for token in match.groups():
            negative = token.startswith("-")
            digits = token[1:] if token[:1] in "+-" else token
            value = 0
            for char in digits:
                value = min(1001, value * 10 + ord(char) - ord("0"))
            values.append(-value if negative else value)
        return values

    first = parse_line(lines[0])
    second = parse_line(lines[1])
    if first is None or second is None:
        return False, "format: each line must contain exactly two ASCII integers"

    v1, v2 = first
    t, d = second

    if not (1 <= v1 <= 100 and 1 <= v2 <= 100):
        return False, "range: endpoint speeds must be between 1 and 100"
    if not (2 <= t <= 100 and 0 <= d <= 10):
        return False, "range: t or d is outside its allowed range"
    if abs(v1 - v2) > (t - 1) * d:
        return False, "promise: endpoint speeds cannot be reached within t seconds"

    return True, ""
