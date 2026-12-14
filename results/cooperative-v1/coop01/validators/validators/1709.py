import re


def validate(input_text: str) -> tuple[bool, str]:
    def fail(reason: str) -> tuple[bool, str]:
        return False, reason

    if not isinstance(input_text, str):
        return fail("format: input must be text")
    if any(ord(ch) > 127 for ch in input_text):
        return fail("format: non-ASCII input")
    input_text = input_text.replace("\r\n", "\n")
    if "\r" in input_text:
        return fail("format: invalid line ending")
    if input_text.endswith("\n"):
        input_text = input_text[:-1]
    lines = input_text.split("\n")

    def parse_line(line: str):
        stripped = line.strip(" \t")
        if not stripped:
            return None, "format"
        tokens = re.split(r"[ \t]+", stripped)
        values = []
        for token in tokens:
            if re.fullmatch(r"[+-]?[0-9]+", token) is None:
                return None, "format"
            sign = ""
            digits = token
            if token[0] in "+-":
                sign, digits = token[0], token[1:]
            digits = digits.lstrip("0") or "0"
            if len(digits) > 10:
                return None, "range"
            values.append(int(sign + digits))
        return values, ""

    if not lines:
        return fail("format: missing input")
    first, error = parse_line(lines[0])
    if error:
        return fail(f"{error}: invalid first line")
    if len(first) != 3:
        return fail("count: first line must contain three integers")
    n, m, k = first
    if not (1 <= n <= 100 and 1 <= m <= 100 and 1 <= k <= n):
        return fail("range: n, m, or k is outside its allowed range")
    if len(lines) != n + 2:
        return fail("count: expected one color line and n cost lines")

    colors, error = parse_line(lines[1])
    if error:
        return fail(f"{error}: invalid color line")
    if len(colors) != n:
        return fail("count: color line must contain n integers")
    if any(not 0 <= color <= m for color in colors):
        return fail("range: initial color is outside 0..m")

    for i in range(n):
        costs, error = parse_line(lines[i + 2])
        if error:
            return fail(f"{error}: invalid cost line")
        if len(costs) != m:
            return fail("count: each cost line must contain m integers")
        if any(not 1 <= cost <= 10**9 for cost in costs):
            return fail("range: paint cost is outside 1..10^9")

    return True, ""
