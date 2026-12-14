def validate(input_text: str) -> tuple[bool, str]:
    def tokens(line):
        result = []
        i = 0
        while i < len(line):
            while i < len(line) and line[i] in " \t":
                i += 1
            if i == len(line):
                break
            start = i
            while i < len(line) and line[i] not in " \t":
                i += 1
            result.append(line[start:i])
        return result

    def parse_integer(token):
        if not token:
            return None
        i = 0
        sign = 1
        if token[0] in "+-":
            if token[0] == "-":
                sign = -1
            i = 1
        if i == len(token):
            return None

        value = 0
        overflow = False
        for char in token[i:]:
            if char < "0" or char > "9":
                return None
            if not overflow:
                value = value * 10 + ord(char) - ord("0")
                if value > 10**10:
                    overflow = True
        return sign * value, overflow

    try:
        text = input_text.replace("\r\n", "\n")
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        if not lines:
            return False, "format: missing test-count line"

        first = tokens(lines[0])
        if len(first) != 1:
            return False, "format: expected one integer on the first line"
        parsed_t = parse_integer(first[0])
        if parsed_t is None:
            return False, "format: invalid test count"
        t, overflow = parsed_t
        if overflow or not 1 <= t <= 100:
            return False, "range: test count must be between 1 and 100"

        if len(lines) != t + 1:
            return False, "count: expected exactly one line per game"

        for index in range(1, t + 1):
            fields = tokens(lines[index])
            if len(fields) != 2:
                return False, f"format: expected two integers on game line {index}"
            parsed_n = parse_integer(fields[0])
            parsed_k = parse_integer(fields[1])
            if parsed_n is None or parsed_k is None:
                return False, f"format: invalid integer on game line {index}"
            n, n_overflow = parsed_n
            k, k_overflow = parsed_k
            if n_overflow or not 0 <= n <= 10**9:
                return False, f"range: n on game line {index} must be between 0 and 1000000000"
            if k_overflow or not 3 <= k <= 10**9:
                return False, f"range: k on game line {index} must be between 3 and 1000000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
