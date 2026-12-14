def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        for line in lines:
            if any(ch not in " \t+-0123456789" for ch in line):
                return False, "format: invalid character"

        first = lines[0].split()
        if len(first) != 3:
            return False, "count: first line must contain three integers"

        def bounded(token: str, low: int, high: int):
            if not token:
                return None
            if token[0] in "+-":
                sign, digits = token[0], token[1:]
            else:
                sign, digits = "", token
            if not digits or any(ch < "0" or ch > "9" for ch in digits):
                return None
            magnitude = digits.lstrip("0") or "0"
            if sign == "-" and magnitude != "0":
                return None
            if len(magnitude) > len(str(high)):
                return None
            value = int(magnitude)
            if value < low or value > high:
                return None
            return value

        n = bounded(first[0], 1, 200000)
        k = bounded(first[1], 1, 10)
        x = bounded(first[2], 2, 8)
        if n is None or k is None or x is None:
            return False, "range: n, k, or x is outside its allowed range"

        second = lines[1].split()
        if len(second) != n:
            return False, "count: second line must contain exactly n integers"
        for token in second:
            if bounded(token, 0, 10**9) is None:
                return False, "range: array value is outside 0..10^9"

        return True, ""
    except Exception:
        return False, "format: malformed input"
