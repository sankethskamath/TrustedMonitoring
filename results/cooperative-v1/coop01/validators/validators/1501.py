def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        if len(lines) < 2:
            return False, "format: missing input line"

        header = re.fullmatch(
            r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*",
            lines[0],
        )
        if header is None:
            return False, "format: expected two integers on the first line"

        try:
            n = int(header.group(1))
            m = int(header.group(2))
        except ValueError:
            return False, "range: integer is too large"

        if not 1 <= n <= 10**6:
            return False, "range: n must be between 1 and 10^6"
        if m < 0:
            return False, "range: m must be nonnegative"

        p = lines[1]
        if not p or any(not ("a" <= ch <= "z") for ch in p):
            return False, "alphabet: p must contain lowercase English letters"
        if len(p) > n:
            return False, "range: length of p exceeds n"

        upper = n - len(p) + 1
        if m > upper:
            return False, "range: m exceeds n - |p| + 1"

        if m == 0:
            if len(lines) == 2:
                return True, ""
            if len(lines) == 3 and not lines[2].strip(" \t"):
                return True, ""
            return False, "format: unexpected input after p"

        if len(lines) != 3:
            return False, "format: expected one line of positions"

        position_line = lines[2]
        tokens = re.findall(r"[^ \t]+", position_line)
        if len(tokens) != m:
            return False, "count: expected exactly m positions"

        previous = 0
        for token in tokens:
            if re.fullmatch(r"[+-]?[0-9]+", token) is None:
                return False, "format: positions must be ASCII integers"
            try:
                position = int(token)
            except ValueError:
                return False, "range: position integer is too large"
            if not 1 <= position <= upper:
                return False, "range: position is outside the valid bounds"
            if position <= previous:
                return False, "order: positions must be strictly increasing"
            previous = position

        return True, ""
    except Exception:
        return False, "format: malformed input"
