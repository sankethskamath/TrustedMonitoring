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

        def tokens(line: str) -> list[str] | None:
            fields = line.split()
            if not fields or any(
                not field.isascii() or not field.isdigit() for field in fields
            ):
                return None
            return fields

        first = tokens(lines[0])
        if first is None or len(first) != 1:
            return False, "format: first line must contain one integer"
        n = int(first[0])
        if not 1 <= n <= 200_000:
            return False, "range: n must be between 1 and 200000"

        values = tokens(lines[1])
        if values is None:
            return False, "format: second line must contain integers"
        if len(values) != n:
            return False, "count: expected n integers on the second line"
        for field in values:
            if int(field) >= 1 << 20:
                return False, "range: each value must be less than 2^20"

        return True, ""
    except Exception:
        return False, "format: malformed input"
