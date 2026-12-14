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
        if not lines:
            return False, "format: missing input"

        integer_line = re.compile(
            r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*"
        )

        if not integer_line.fullmatch(lines[0]):
            return False, "format: invalid n and m line"
        header = re.findall(r"[+-]?[0-9]+", lines[0])
        if len(header) != 2:
            return False, "format: expected n and m"
        n, m = map(int, header)
        if not (1 <= n <= 300000 and 1 <= m <= 300000):
            return False, "range: n and m must be between 1 and 300000"

        if len(lines) != m + 2:
            return False, "count: expected one permutation line and m pair lines"

        if not integer_line.fullmatch(lines[1]):
            return False, "format: invalid permutation line"
        permutation = re.findall(r"[+-]?[0-9]+", lines[1])
        if len(permutation) != n:
            return False, "count: permutation must contain n integers"

        seen = set()
        for token in permutation:
            value = int(token)
            if not 1 <= value <= n:
                return False, "range: permutation element outside 1..n"
            if value in seen:
                return False, "distinctness: permutation elements must be distinct"
            seen.add(value)

        for line in lines[2:]:
            if not integer_line.fullmatch(line):
                return False, "format: invalid foe-pair line"
            pair = re.findall(r"[+-]?[0-9]+", line)
            if len(pair) != 2:
                return False, "format: each foe pair must contain two integers"
            a, b = map(int, pair)
            if not (1 <= a <= n and 1 <= b <= n):
                return False, "range: foe-pair endpoint outside 1..n"
            if a == b:
                return False, "distinctness: foe-pair endpoints must differ"

        return True, ""
    except Exception:
        return False, "format: malformed input"
