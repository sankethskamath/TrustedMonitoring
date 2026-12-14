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

        def tokens_on_line(line):
            if any(ch not in " \t+-0123456789" for ch in line):
                return None
            stripped = line.strip(" \t")
            return stripped.split() if stripped else None

        def parse_integer(token, cap):
            if not token:
                return None
            sign = 1
            if token[0] in "+-":
                if token[0] == "-":
                    sign = -1
                token = token[1:]
            if not token or any(ch < "0" or ch > "9" for ch in token):
                return None
            value = 0
            for ch in token:
                value = value * 10 + ord(ch) - 48
                if value > cap:
                    value = cap + 1
                    break
            return sign * value

        first = tokens_on_line(lines[0])
        if first is None or len(first) != 2:
            return False, "format: first line must contain two integers"

        n = parse_integer(first[0], 100000)
        k = parse_integer(first[1], 100000)
        if n is None or k is None:
            return False, "format: invalid integer"
        if not (1 <= k <= n <= 100000):
            return False, "range: require 1 <= k <= n <= 100000"

        second = tokens_on_line(lines[1])
        if second is None:
            return False, "format: second line must contain integers"
        if len(second) != n:
            return False, "count: second line must contain exactly n integers"

        for token in second:
            value = parse_integer(token, 1000)
            if value is None:
                return False, "format: invalid integer"
            if not 1 <= value <= 1000:
                return False, "range: each task power must be from 1 to 1000"

        if n % k != 0:
            return False, "promise: n must be divisible by k"

        return True, ""
    except Exception:
        return False, "format: malformed input"
