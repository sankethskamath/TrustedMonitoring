import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 3:
            return False, "format: expected exactly three lines"

        def fields(line: str) -> list[str] | None:
            line = line.strip(" \t")
            if not line:
                return None
            return re.split(r"[ \t]+", line)

        parsed = [fields(line) for line in lines]
        if any(row is None for row in parsed):
            return False, "format: missing line contents"

        first, operations, parents = parsed
        if len(first) != 1:
            return False, "format: first line must contain one integer"
        if re.fullmatch(r"[+-]?[0-9]+", first[0]) is None:
            return False, "format: invalid integer"
        try:
            n = int(first[0])
        except ValueError:
            return False, "range: n is outside the allowed range"
        if not 2 <= n <= 300_000:
            return False, "range: n must be between 2 and 300000"

        if len(operations) != n:
            return False, "count: expected n operation values"
        for value in operations:
            if re.fullmatch(r"[+-]?[0-9]+", value) is None:
                return False, "format: invalid operation integer"
            try:
                op = int(value)
            except ValueError:
                return False, "alphabet: operation must be 0 or 1"
            if op not in (0, 1):
                return False, "alphabet: operation must be 0 or 1"

        if len(parents) != n - 1:
            return False, "count: expected n-1 parent values"
        for index, value in enumerate(parents, start=2):
            if re.fullmatch(r"[+-]?[0-9]+", value) is None:
                return False, "format: invalid parent integer"
            try:
                parent = int(value)
            except ValueError:
                return False, "range: parent is outside the allowed range"
            if not 1 <= parent < index:
                return False, "range: each parent must be between 1 and i-1"

        return True, ""
    except Exception:
        return False, "format: malformed input"
