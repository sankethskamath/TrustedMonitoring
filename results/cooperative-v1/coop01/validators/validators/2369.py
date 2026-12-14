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
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        for line in lines:
            if any(ch not in " \t" and not ("0" <= ch <= "9") and ch != "-" for ch in line):
                return False, "format: invalid character"

        def parse_integer(token):
            if not token:
                return None
            digits = token[1:] if token[0] == "-" else token
            if not digits or any(ch < "0" or ch > "9" for ch in digits):
                return None
            magnitude = digits.lstrip("0") or "0"
            if len(magnitude) > 10:
                return "large"
            value = int(magnitude)
            return -value if token[0] == "-" else value

        header = lines[0].split()
        if len(header) != 2:
            return False, "format: expected N and K"
        n = parse_integer(header[0])
        k = parse_integer(header[1])
        if n is None or k is None:
            return False, "format: invalid integer"
        if n == "large" or k == "large":
            return False, "range: N and K must be between 1 and 100000"
        if not (1 <= n <= 100000 and 1 <= k <= n):
            return False, "range: require 1 <= K <= N <= 100000"

        values = lines[1].split()
        if len(values) != n:
            return False, "count: expected exactly N integers"

        for token in values:
            value = parse_integer(token)
            if value is None:
                return False, "format: invalid integer"
            if value == "large" or abs(value) > 10**9:
                return False, "range: each integer must have absolute value at most 1000000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
