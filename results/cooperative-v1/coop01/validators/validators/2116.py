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

        def fields(line: str) -> list[str] | None:
            stripped = line.strip(" \t")
            if not stripped:
                return None
            return __import__("re").split(r"[ \t]+", stripped)

        def integers(line: str, expected: int) -> list[int] | None:
            parts = fields(line)
            if parts is None or len(parts) != expected:
                return None
            values = []
            for part in parts:
                if not part or any(ch not in "+-0123456789" for ch in part):
                    return None
                digits = part[1:] if part[0] in "+-" else part
                if not digits or any(ch not in "0123456789" for ch in digits):
                    return None
                try:
                    values.append(int(part))
                except ValueError:
                    return None
            return values

        if not lines:
            return False, "format: missing input"
        header = integers(lines[0], 3)
        if header is None:
            return False, "format: expected three integers on the first line"
        n, m, k = header
        if not (1 <= n <= 100 and 1 <= k <= 100 and 1 <= m <= k):
            return False, "range: n, m, or k is out of bounds"
        if len(lines) != n + 2:
            return False, "count: expected one item line and n order lines"

        initial = integers(lines[1], k)
        if initial is None:
            return False, "count: expected k integers on the item line"
        if any(not 1 <= x <= k for x in initial):
            return False, "range: item position is out of bounds"
        if len(set(initial)) != k:
            return False, "distinctness: initial items must be distinct"

        for i in range(n):
            order = integers(lines[i + 2], m)
            if order is None:
                return False, f"count: expected m integers on order line {i + 1}"
            if any(not 1 <= x <= k for x in order):
                return False, f"range: item is out of bounds on order line {i + 1}"
            if len(set(order)) != m:
                return False, f"distinctness: items repeat on order line {i + 1}"

        return True, ""
    except Exception:
        return False, "format: malformed input"
