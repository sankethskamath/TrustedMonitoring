def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 3:
        return False, "format: expected exactly three lines"

    def parse_line(line):
        tokens = line.split(" ")
        if any(not token for token in tokens):
            return None
        values = []
        for token in tokens:
            if not token or any(ch < "0" or ch > "9" for ch in token):
                return None
            values.append(int(token))
        return values

    first = parse_line(lines[0])
    if first is None or len(first) != 1:
        return False, "format: first line must contain one integer"
    n = first[0]
    if not 3 <= n <= 100:
        return False, "range: n must be between 3 and 100"

    distances = parse_line(lines[1])
    if distances is None:
        return False, "format: invalid distance line"
    if len(distances) != n:
        return False, "count: expected n distances"
    if any(not 1 <= d <= 100 for d in distances):
        return False, "range: distances must be between 1 and 100"

    stations = parse_line(lines[2])
    if stations is None or len(stations) != 2:
        return False, "format: third line must contain two integers"
    if any(not 1 <= s <= n for s in stations):
        return False, "range: station numbers must be between 1 and n"

    return True, ""
