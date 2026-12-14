def validate(input_text: str) -> tuple[bool, str]:
    def fail(reason: str) -> tuple[bool, str]:
        return False, reason

    if not isinstance(input_text, str):
        return fail("format: input must be text")

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return fail("format: invalid line ending")
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 3:
        return fail("format: expected exactly three lines")

    def tokens(line: str):
        if any(ch != " " and ch != "\t" and not ("0" <= ch <= "9") for ch in line):
            return None
        return line.split()

    def small_int(token: str) -> int:
        value = 0
        for ch in token:
            value = min(101, value * 10 + ord(ch) - ord("0"))
        return value

    first = tokens(lines[0])
    if first is None or len(first) != 1:
        return fail("format: first line must contain one integer")
    n = small_int(first[0])
    if not 1 <= n <= 100:
        return fail("range: n must be between 1 and 100")

    seen_by_player = []
    for line in lines[1:]:
        row = tokens(line)
        if row is None or not row:
            return fail("format: expected a count and level indices")
        count = small_int(row[0])
        if count > n:
            return fail("range: level count exceeds n")
        if len(row) != count + 1:
            return fail("count: level count does not match the indices")

        seen = set()
        for token in row[1:]:
            level = small_int(token)
            if not 1 <= level <= n:
                return fail("range: level index must be between 1 and n")
            if level in seen:
                return fail("distinctness: repeated level index")
            seen.add(level)
        seen_by_player.append(seen)

    return True, ""
