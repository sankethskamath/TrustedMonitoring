def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        def tokens_on_line(line):
            line = line.strip(" \t")
            if not line:
                return []
            tokens = []
            start = 0
            for i, ch in enumerate(line):
                if ch in " \t":
                    if start < i:
                        tokens.append(line[start:i])
                    start = i + 1
            if start < len(line):
                tokens.append(line[start:])
            return tokens

        def parse_integer(token, max_digits):
            if not token:
                return None
            digits = token
            if token[0] in "+-":
                digits = token[1:]
            if not digits or any(ch < "0" or ch > "9" for ch in digits):
                return None
            normalized = digits.lstrip("0") or "0"
            if len(normalized) > max_digits:
                return "out_of_range"
            value = int(normalized)
            if token[0] == "-":
                value = -value
            return value

        first = tokens_on_line(lines[0])
        if len(first) != 1:
            return False, "format: first line must contain one integer"
        n = parse_integer(first[0], 6)
        if n is None:
            return False, "format: invalid integer on first line"
        if n == "out_of_range" or not 3 <= n <= 100_000:
            return False, "range: n must be between 3 and 100000"

        coordinates = tokens_on_line(lines[1])
        if len(coordinates) != n:
            return False, "count: expected exactly n coordinates"

        seen = set()
        for token in coordinates:
            value = parse_integer(token, 10)
            if value is None:
                return False, "format: invalid coordinate integer"
            if value == "out_of_range" or not -1_000_000_000 <= value <= 1_000_000_000:
                return False, "range: coordinate outside allowed bounds"
            if value in seen:
                return False, "distinctness: coordinates must be distinct"
            seen.add(value)

        return True, ""
    except Exception:
        return False, "format: malformed input"
