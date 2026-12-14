def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 3:
            return False, "format: expected exactly three lines"

        parsed = []
        for line in lines:
            if line.endswith("\r"):
                line = line[:-1]
            if any(ch not in " \t" and not ("0" <= ch <= "9") and ch not in "+-" for ch in line):
                return False, "format: invalid character"
            tokens = line.strip(" \t").split()
            if not tokens:
                return False, "format: empty line"
            values = []
            for token in tokens:
                digits = token[1:] if token[:1] in ("+", "-") else token
                if not digits or any(not ("0" <= ch <= "9") for ch in digits):
                    return False, "format: invalid integer"
                values.append(int(token, 10))
            parsed.append(values)

        if len(parsed[0]) != 2:
            return False, "format: first line must contain two integers"
        n, m = parsed[0]
        if not 1 <= n <= 2000:
            return False, "range: n must be between 1 and 2000"
        if not 1 <= m <= 10**9:
            return False, "range: m must be between 1 and 10^9"
        if len(parsed[1]) != n or len(parsed[2]) != n:
            return False, "count: each sequence must contain exactly n integers"

        a, b = parsed[1], parsed[2]
        if any(not 0 <= v < m for v in a) or any(not 0 <= v < m for v in b):
            return False, "range: sequence elements must be in [0, m)"

        target = {}
        for v in b:
            target[v] = target.get(v, 0) + 1

        possible = False
        for bv in set(b):
            shift = (bv - a[0]) % m
            counts = {}
            for av in a:
                v = (av + shift) % m
                counts[v] = counts.get(v, 0) + 1
            if counts == target:
                possible = True
                break

        if not possible:
            return False, "promise: no cyclic shift makes the sequences equal as multisets"
        return True, ""
    except Exception:
        return False, "format: malformed input"
