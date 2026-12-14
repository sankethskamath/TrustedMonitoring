def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    try:
        import re

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        integer_pattern = re.compile(r"[+-]?[0-9]+")
        first = lines[0].strip(" \t")
        if not first or not integer_pattern.fullmatch(first):
            return False, "format: invalid N"
        n = int(first)
        if not 2 <= n <= 10**5:
            return False, "range: N must be between 2 and 100000"

        second = lines[1].strip(" \t")
        if not second:
            return False, "count: missing permutation"
        values = re.split(r"[ \t]+", second)
        if len(values) != n:
            return False, "count: expected exactly N permutation values"

        seen = set()
        for token in values:
            if not integer_pattern.fullmatch(token):
                return False, "format: invalid permutation value"
            value = int(token)
            if not 1 <= value <= n:
                return False, "range: permutation value out of range"
            if value in seen:
                return False, "distinctness: permutation values must be distinct"
            seen.add(value)

        return True, ""
    except Exception:
        return False, "format: malformed input"
