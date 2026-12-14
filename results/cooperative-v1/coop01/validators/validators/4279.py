def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if not lines or any(not line for line in lines):
        return False, "format: empty or missing line"

    def parse_ascii_integer(token: str):
        if not token or any(ch < "0" or ch > "9" for ch in token):
            return None
        try:
            return int(token)
        except ValueError:
            return None

    q = parse_ascii_integer(lines[0])
    if q is None:
        return False, "format: expected an ASCII integer for q"
    if not 1 <= q <= 500:
        return False, "range: q must be between 1 and 500"
    if len(lines) != q + 1:
        return False, "count: expected exactly q query lines"

    for i, line in enumerate(lines[1:], 1):
        k = parse_ascii_integer(line)
        if k is None:
            return False, f"format: query {i} must be one ASCII integer"
        if not 1 <= k <= 10**9:
            return False, f"range: query {i} must be between 1 and 10^9"

    return True, ""
