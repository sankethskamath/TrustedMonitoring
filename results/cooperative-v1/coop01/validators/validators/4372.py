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

        import re

        if re.fullmatch(r"[ \t]*[0-9]+[ \t]*", lines[0]) is None:
            return False, "format: invalid n"
        n = int(lines[0].strip())
        if not 2 <= n <= 200_000:
            return False, "range: n must be between 2 and 200000"

        if re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", lines[1]) is None:
            return False, "format: invalid sword-count sequence"
        values = lines[1].split()
        if len(values) != n:
            return False, "count: expected exactly n sword counts"

        distinct = False
        first = None
        for token in values:
            value = int(token)
            if not 0 <= value <= 1_000_000_000:
                return False, "range: sword counts must be between 0 and 1000000000"
            if first is None:
                first = value
            elif value != first:
                distinct = True

        if not distinct:
            return False, "promise: at least two sword counts must differ"
        return True, ""
    except Exception:
        return False, "format: malformed input"
