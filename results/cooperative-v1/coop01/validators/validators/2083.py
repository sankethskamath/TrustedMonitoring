def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"
        try:
            input_text.encode("ascii")
        except UnicodeEncodeError:
            return False, "alphabet: non-ASCII character"

        if "\r" in input_text.replace("\r\n", ""):
            return False, "format: invalid line ending"

        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        lines = [line[:-1] if line.endswith("\r") else line for line in lines]

        if len(lines) != 4:
            return False, "format: expected exactly four input lines"
        if any(any(not (ch in " \t" or "!" <= ch <= "~") for ch in line) for line in lines):
            return False, "format: invalid whitespace or control character"

        tokens = [line.split() for line in lines]
        if any(not row for row in tokens):
            return False, "format: empty input line"
        if len(tokens[0]) != 3:
            return False, "format: first line must contain n, T, and c"

        def uint(s: str, maximum: int):
            if not s or any(ch < "0" or ch > "9" for ch in s):
                return None
            normalized = s.lstrip("0") or "0"
            bound = str(maximum)
            if len(normalized) > len(bound) or (
                len(normalized) == len(bound) and normalized > bound
            ):
                return None
            return int(normalized)

        n = uint(tokens[0][0], 200000)
        T = uint(tokens[0][1], 200000)
        if n is None or n < 1:
            return False, "range: n must be between 1 and 200000"
        if T is None or not (1 <= T <= n):
            return False, "range: T must be between 1 and n"

        c_token = tokens[0][2]
        parts = c_token.split(".")
        if (
            len(parts) != 2
            or not parts[0]
            or len(parts[1]) != 6
            or any(ch < "0" or ch > "9" for ch in parts[0])
            or any(ch < "0" or ch > "9" for ch in parts[1])
        ):
            return False, "format: c must have exactly six digits after the decimal point"
        whole = uint(parts[0], 100)
        if whole is None:
            return False, "range: c must satisfy 1 < c <= 100"
        c_scaled = whole * 1000000 + int(parts[1])
        if not (1000000 < c_scaled <= 100000000):
            return False, "range: c must satisfy 1 < c <= 100"

        if len(tokens[1]) != n:
            return False, "count: expected exactly n query counts"
        for value in tokens[1]:
            a = uint(value, 1000000)
            if a is None or a < 1:
                return False, "range: each query count must be between 1 and 1000000"

        if len(tokens[2]) != 1:
            return False, "format: third line must contain only m"
        m = uint(tokens[2][0], n)
        if m is None or m < 1:
            return False, "range: m must be between 1 and n"

        if len(tokens[3]) != m:
            return False, "count: expected exactly m moments"
        previous = 0
        for value in tokens[3]:
            p = uint(value, n)
            if p is None or p < T:
                return False, "range: each moment must be between T and n"
            if p <= previous:
                return False, "order: moments must be strictly increasing"
            previous = p

        return True, ""
    except Exception:
        return False, "format: malformed input"
