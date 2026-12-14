def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if text.endswith("\n"):
        text = text[:-1]
    lines = text.split("\n")

    def parse_bounded(digits: str, limit: int) -> int:
        value = 0
        for ch in digits:
            if ch < "0" or ch > "9":
                return -1
            value = value * 10 + ord(ch) - ord("0")
            if value > limit:
                return limit + 1
        return value

    if not lines[0]:
        return False, "format: missing record count"
    n = parse_bounded(lines[0], 100)
    if n < 1:
        return False, "range: record count must be between 1 and 100"
    if n > 100:
        return False, "range: record count must be between 1 and 100"
    if len(lines) != n + 1:
        return False, "count: expected exactly n event lines"

    previous = {}
    for i, line in enumerate(lines[1:], 1):
        if len(line) < 3 or line[0] not in "+-" or line[1] != " ":
            return False, f"format: malformed event on line {i + 1}"
        reader = parse_bounded(line[2:], 1_000_000)
        if reader < 1 or reader > 1_000_000:
            return False, f"range: reader number on line {i + 1} must be 1..1000000"
        sign = line[0]
        if reader in previous and previous[reader] == sign:
            return False, f"promise: consecutive events for reader {reader} must differ"
        previous[reader] = sign

    return True, ""
