import re


def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if re.fullmatch(r"[ \t]*[0-9]+[ \t]*", lines[0]) is None:
            return False, "format: expected test count"

        t = int(re.search(r"[0-9]+", lines[0]).group())
        if not 1 <= t <= 200:
            return False, "range: test count must be from 1 to 200"
        if len(lines) != 1 + 2 * t:
            return False, "count: expected exactly two lines per test case"

        total_n = 0
        for case in range(t):
            header = lines[1 + 2 * case]
            positions = lines[2 + 2 * case]

            if re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", header) is None:
                return False, "format: invalid test-case header"
            header_values = [int(x) for x in re.findall(r"[0-9]+", header)]
            if len(header_values) != 2:
                return False, "count: each header must contain n and k"

            n, k = header_values
            if not 1 <= n <= 200 or not 1 <= k <= n:
                return False, "range: n or k is out of range"
            total_n += n
            if total_n > 200:
                return False, "range: sum of n exceeds 200"

            if re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", positions) is None:
                return False, "format: invalid tap positions"
            xs = [int(x) for x in re.findall(r"[0-9]+", positions)]
            if len(xs) != k:
                return False, "count: expected exactly k tap positions"
            if any(x < 1 or x > n for x in xs):
                return False, "range: tap position is outside 1..n"
            if any(xs[i - 1] >= xs[i] for i in range(1, k)):
                return False, "order: tap positions must be strictly increasing"

        return True, ""
    except Exception:
        return False, "format: malformed input"
