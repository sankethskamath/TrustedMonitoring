def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        for ch in text:
            code = ord(ch)
            if ch not in "\n\t " and not (33 <= code <= 126):
                return False, "format: invalid character"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) < 3:
            return False, "count: missing required lines"

        def tokens(line):
            return line.split()

        def bounded_int(token, low, high):
            if not token:
                return None
            i = 0
            negative = False
            if token[0] in "+-":
                negative = token[0] == "-"
                i = 1
            if i == len(token):
                return None
            digits = token[i:]
            if any(ch < "0" or ch > "9" for ch in digits):
                return None
            significant = digits.lstrip("0") or "0"
            if negative:
                if significant == "0":
                    value = 0
                else:
                    return None
            else:
                limit = str(high)
                if len(significant) > len(limit) or (
                    len(significant) == len(limit) and significant > limit
                ):
                    return None
                value = int(significant)
            if value < low or value > high:
                return None
            return value

        first = tokens(lines[0])
        if len(first) != 1:
            return False, "format: first line must contain one integer"
        n = bounded_int(first[0], 1, 200000)
        if n is None:
            return False, "range: n must be between 1 and 200000"

        second = tokens(lines[1])
        if len(second) != n:
            return False, "count: sequence must contain exactly n integers"
        for token in second:
            if bounded_int(token, 1, 10**9) is None:
                return False, "range: sequence values must be between 1 and 1000000000"

        third = tokens(lines[2])
        if len(third) != 1:
            return False, "format: third line must contain one integer"
        m = bounded_int(third[0], 1, 200000)
        if m is None:
            return False, "range: m must be between 1 and 200000"

        if len(lines) != 3 + m:
            return False, "count: expected exactly m request lines"

        for line in lines[3:]:
            pair = tokens(line)
            if len(pair) != 2:
                return False, "format: each request line must contain two integers"
            k = bounded_int(pair[0], 1, n)
            pos = bounded_int(pair[1], 1, n)
            if k is None or pos is None:
                return False, "range: request values are out of range"
            if pos > k:
                return False, "range: request position must not exceed k"

        return True, ""
    except Exception:
        return False, "format: malformed input"
