def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str) or not input_text.isascii():
            return False, "format: input must contain only ASCII characters"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 4:
            return False, "format: expected exactly four lines"

        def parse_line(line: str) -> list[int] | None:
            tokens = line.split()
            if not tokens:
                return None
            values = []
            for token in tokens:
                if not token or token.strip("+-").isascii() is False:
                    return None
                digits = token[1:] if token[:1] in ("+", "-") else token
                if not digits or not all("0" <= c <= "9" for c in digits):
                    return None
                values.append(int(token))
            return values

        first = parse_line(lines[0])
        if first is None or len(first) != 3:
            return False, "format: first line must contain three integers"

        k1, k2, k3 = first
        if any(k < 1 or k > 200_000 for k in first) or k1 + k2 + k3 > 200_000:
            return False, "range: invalid participant counts"

        counts = (k1, k2, k3)
        n = k1 + k2 + k3
        seen = set()

        for i, (line, expected) in enumerate(zip(lines[1:], counts), start=1):
            values = parse_line(line)
            if values is None or len(values) != expected:
                return False, f"count: line {i + 1} must contain {expected} integers"
            for value in values:
                if value < 1 or value > n:
                    return False, "range: problem number outside 1..n"
                if value in seen:
                    return False, "distinctness: problem number appears more than once"
                seen.add(value)

        return True, ""
    except Exception:
        return False, "format: malformed input"
