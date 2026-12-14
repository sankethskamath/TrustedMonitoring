def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        def tokens(line):
            stripped = line.strip(" \t")
            if not stripped:
                return []
            return re.split(r"[ \t]+", stripped)

        import re

        first = tokens(lines[0])
        if len(first) != 2 or any(re.fullmatch(r"[0-9]+", x) is None for x in first):
            return False, "format: first line must contain two integers"
        n, m = map(int, first)
        if not 2 <= n <= 200_000 or not 2 <= m <= 10:
            return False, "range: n or m is out of bounds"

        second = tokens(lines[1])
        if len(second) != n or any(re.fullmatch(r"[0-9]+", x) is None for x in second):
            return False, "format: second line must contain exactly n integers"

        counts = [0] * m
        for token in second:
            genre = int(token)
            if not 1 <= genre <= m:
                return False, "range: genre is out of bounds"
            counts[genre - 1] += 1

        if any(count == 0 for count in counts):
            return False, "promise: every genre must occur"

        ways = sum(counts[i] * counts[j] for i in range(m) for j in range(i + 1, m))
        if ways > 2_000_000_000:
            return False, "promise: answer exceeds 2·10^9"

        return True, ""
    except Exception:
        return False, "format: malformed input"
