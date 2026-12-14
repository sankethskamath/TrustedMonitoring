def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text[:-1] if input_text.endswith("\n") else input_text
        lines = text.split("\n")
        if len(lines) != 3:
            return False, "format: expected exactly three lines"

        def tokens(line: str) -> list[str]:
            if line.endswith("\r"):
                line = line[:-1]
            return [part for part in line.strip(" \t").replace("\t", " ").split(" ") if part]

        first = tokens(lines[0])
        if len(first) != 1:
            return False, "format: first line must contain one integer"

        def bounded_integer(token: str, maximum: int) -> int | None:
            if not token or any(ch < "0" or ch > "9" for ch in token):
                return None
            normalized = token.lstrip("0") or "0"
            limit = str(maximum)
            if len(normalized) > len(limit) or (len(normalized) == len(limit) and normalized > limit):
                return None
            return int(normalized)

        n = bounded_integer(first[0], 200000)
        if n is None or n < 1:
            return False, "range: n must be between 1 and 200000"

        p_tokens = tokens(lines[1])
        if len(p_tokens) != n:
            return False, "count: permutation must contain n integers"

        seen = set()
        for token in p_tokens:
            value = bounded_integer(token, n)
            if value is None or value < 1:
                return False, "range: permutation values must be between 1 and n"
            if value in seen:
                return False, "distinctness: permutation values must be distinct"
            seen.add(value)

        b_tokens = tokens(lines[2])
        if len(b_tokens) != n:
            return False, "count: sequence b must contain n integers"
        for token in b_tokens:
            if token not in ("0", "1"):
                return False, "alphabet: b must contain only zeros and ones"

        return True, ""
    except Exception:
        return False, "format: malformed input"
