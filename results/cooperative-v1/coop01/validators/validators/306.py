def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text
        if text.endswith("\n"):
            text = text[:-1]
            if text.endswith("\r"):
                text = text[:-1]

        if "\n" in text or "\r" in text:
            return False, "format: expected exactly one line"

        line = text.strip(" \t")
        if not line:
            return False, "format: expected four integers"

        fields = __import__("re").split(r"[ \t]+", line)
        if len(fields) != 4 or any(
            __import__("re").fullmatch(r"[+-]?[0-9]+", field) is None
            for field in fields
        ):
            return False, "format: expected four ASCII integers"

        try:
            a, b, p, x = map(int, fields)
        except ValueError:
            return False, "range: integer is too large"

        if not (2 <= p <= 1_000_003):
            return False, "range: p must be between 2 and 1000003"
        if not (1 <= a < p and 1 <= b < p):
            return False, "range: a and b must be between 1 and p-1"
        if not (1 <= x <= 10**12):
            return False, "range: x must be between 1 and 1000000000000"

        divisor = 2
        while divisor * divisor <= p:
            if p % divisor == 0:
                return False, "promise: p must be prime"
            divisor += 1

        return True, ""
    except Exception:
        return False, "format: malformed input"
