def validate(input_text: str) -> tuple[bool, str]:
    try:
        if type(input_text) is not str:
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        def tokens(line: str) -> list[str]:
            cleaned = line.strip(" \t").replace("\t", " ")
            return [part for part in cleaned.split(" ") if part]

        first = tokens(lines[0])
        if len(first) != 1:
            return False, "format: first line must contain one integer"

        def parse_bounded(token: str, upper: int):
            if not token:
                return None
            value = 0
            for char in token:
                if char < "0" or char > "9":
                    return None
                value = value * 10 + ord(char) - ord("0")
                if value > upper:
                    value = upper + 1
            return value

        n = parse_bounded(first[0], 200_000)
        if n is None:
            return False, "format: invalid integer on first line"
        if not 1 <= n <= 200_000:
            return False, "range: n must be between 1 and 200000"

        values = tokens(lines[1])
        if len(values) != n:
            return False, "count: second line must contain exactly n integers"

        previous = 0
        for token in values:
            value = parse_bounded(token, 1_000_000_000)
            if value is None:
                return False, "format: invalid difficulty integer"
            if not 1 <= value <= 1_000_000_000:
                return False, "range: difficulties must be between 1 and 1000000000"
            if value <= previous:
                return False, "order: difficulties must be distinct and increasing"
            previous = value

        return True, ""
    except Exception:
        return False, "format: malformed input"
