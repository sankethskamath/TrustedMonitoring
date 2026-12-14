def validate(input_text: str) -> tuple[bool, str]:
    try:
        import re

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

        integer_line = re.compile(r"[ \t]*[0-9]+[ \t]*")
        values_line = re.compile(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*")
        if not integer_line.fullmatch(lines[0]):
            return False, "format: first line must contain one integer"
        if not values_line.fullmatch(lines[1]):
            return False, "format: second line must contain integers"

        m_text = lines[0].strip(" \t").lstrip("0") or "0"
        if len(m_text) > 6:
            return False, "range: m must be between 1 and 200000"
        m = int(m_text)
        if not 1 <= m <= 200000:
            return False, "range: m must be between 1 and 200000"

        tokens = re.split(r"[ \t]+", lines[1].strip(" \t"))
        if len(tokens) != m:
            return False, "count: expected exactly m primes"

        values = []
        for token in tokens:
            value_text = token.lstrip("0") or "0"
            if len(value_text) > 6:
                return False, "range: each prime must be between 2 and 200000"
            value = int(value_text)
            if not 2 <= value <= 200000:
                return False, "range: each prime must be between 2 and 200000"
            values.append(value)

        limit = max(values)
        sieve = bytearray(b"\x01") * (limit + 1)
        sieve[0:2] = b"\x00\x00"
        import math
        for p in range(2, math.isqrt(limit) + 1):
            if sieve[p]:
                start = p * p
                sieve[start:limit + 1:p] = b"\x00" * (((limit - start) // p) + 1)

        if any(not sieve[value] for value in values):
            return False, "promise: each p_i must be prime"

        return True, ""
    except Exception:
        return False, "format: malformed input"
