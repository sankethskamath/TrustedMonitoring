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

        def tokens(line):
            if any(ch not in " \t-0123456789" for ch in line):
                return None
            return line.split()

        first = tokens(lines[0])
        if first is None or len(first) != 1:
            return False, "format: first line must contain one integer"
        if not first[0].isascii() or not first[0].isdigit():
            return False, "format: invalid n"
        n = int(first[0])
        if not 1 <= n <= 200000:
            return False, "range: n must be between 1 and 200000"

        second = tokens(lines[1])
        if second is None or len(second) != n:
            return False, "count: second line must contain exactly n integers"

        seen = set()
        for token in second:
            value_text = token[1:] if token.startswith("-") else token
            if not value_text or not value_text.isascii() or not value_text.isdigit():
                return False, "format: invalid sequence integer"
            value = int(token)
            if value < -1 or value > n or value == 0:
                return False, "range: sequence values must be -1 or between 1 and n"
            if value != -1:
                if value in seen:
                    return False, "distinctness: fixed values must be pairwise distinct"
                seen.add(value)

        return True, ""
    except Exception:
        return False, "format: malformed input"
