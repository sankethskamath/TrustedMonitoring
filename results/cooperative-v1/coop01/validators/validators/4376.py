def validate(input_text: str) -> tuple[bool, str]:
    def fail(reason: str) -> tuple[bool, str]:
        return False, reason

    if not isinstance(input_text, str):
        return fail("format: input must be text")

    lines = input_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    if len(lines) != 3:
        return fail("format: expected exactly three lines")

    normalized = []
    for line in lines:
        if line.endswith("\r"):
            line = line[:-1]
        if "\r" in line:
            return fail("format: malformed line ending")
        if any(ch not in " \t0123456789" for ch in line):
            return fail("format: expected ASCII integers")
        stripped = line.strip(" \t")
        if not stripped:
            return fail("format: empty line")
        normalized.append(stripped.split())

    def parse(token: str, cap: int):
        value = 0
        over = False
        for ch in token:
            digit = ord(ch) - 48
            if digit < 0 or digit > 9:
                return None
            if not over:
                value = value * 10 + digit
                if value > cap:
                    over = True
        return cap + 1 if over else value

    if len(normalized[0]) != 2:
        return fail("count: first line must contain two integers")

    n = parse(normalized[0][0], 200_000)
    m = parse(normalized[0][1], 200_000)
    if n is None or m is None:
        return fail("format: invalid integer")
    if not (1 <= n <= 200_000 and 1 <= m <= 200_000):
        return fail("range: n and m must be from 1 to 200000")

    if len(normalized[1]) != n:
        return fail("count: expected n dormitory sizes")
    if len(normalized[2]) != m:
        return fail("count: expected m letter room numbers")

    sizes = []
    total = 0
    for token in normalized[1]:
        value = parse(token, 10_000_000_000)
        if value is None:
            return fail("format: invalid dormitory size")
        if not 1 <= value <= 10_000_000_000:
            return fail("range: dormitory sizes must be from 1 to 10000000000")
        sizes.append(value)
        total += value

    previous = 0
    for token in normalized[2]:
        value = parse(token, total)
        if value is None:
            return fail("format: invalid letter room number")
        if not 1 <= value <= total:
            return fail("range: letter room number exceeds total rooms")
        if value < previous:
            return fail("order: letter room numbers must be increasing")
        previous = value

    return True, ""
