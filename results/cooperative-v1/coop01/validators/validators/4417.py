def validate(input_text: str) -> tuple[bool, str]:
    def fail(reason: str) -> tuple[bool, str]:
        return False, reason

    try:
        if not isinstance(input_text, str):
            return fail("format: input must be text")

        text = input_text
        if "\r" in text:
            i = 0
            while i < len(text):
                if text[i] == "\r":
                    if i + 1 >= len(text) or text[i + 1] != "\n":
                        return fail("format: invalid line ending")
                    i += 2
                else:
                    i += 1
            text = text.replace("\r\n", "\n")

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if not lines:
            return fail("format: missing input")

        def parse_line(line: str, count: int, label: str):
            if not line or any(ch not in " \t" and not ("0" <= ch <= "9") for ch in line):
                return None, f"format: invalid {label} line"
            tokens = line.split()
            if len(tokens) != count:
                return None, f"count: expected {count} values on {label} line"
            if any(not token.isascii() or not token.isdigit() for token in tokens):
                return None, f"format: invalid integer on {label} line"
            return [int(token) for token in tokens], ""

        values, reason = parse_line(lines[0], 1, "query count")
        if reason:
            return fail(reason)
        q = values[0]
        if not 1 <= q <= 100:
            return fail("range: query count must be between 1 and 100")

        pos = 1
        for _ in range(q):
            if pos >= len(lines):
                return fail("format: missing query header")
            header, reason = parse_line(lines[pos], 2, "query header")
            if reason:
                return fail(reason)
            n, k = header
            if not 1 <= n <= 100:
                return fail("range: n must be between 1 and 100")
            if not 1 <= k <= 10**8:
                return fail("range: k must be between 1 and 10^8")
            pos += 1

            if pos >= len(lines):
                return fail("format: missing product prices")
            prices, reason = parse_line(lines[pos], n, "product prices")
            if reason:
                return fail(reason)
            if any(not 1 <= price <= 10**8 for price in prices):
                return fail("range: prices must be between 1 and 10^8")
            pos += 1

        if pos != len(lines):
            return fail("format: extra lines after the queries")
        return True, ""
    except Exception:
        return False, "format: malformed input"
