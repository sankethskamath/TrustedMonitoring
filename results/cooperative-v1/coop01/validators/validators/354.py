def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        # Accept CRLF line endings, but not carriage returns inside a line.
        normalized = []
        for line in lines:
            if line.endswith("\r"):
                line = line[:-1]
            if "\r" in line:
                return False, "format: malformed line ending"
            normalized.append(line)

        if len(normalized) != 2:
            return False, "count: expected exactly two lines"

        for line in normalized:
            if not 1 <= len(line) <= 1000:
                return False, "range: each name must have length 1 to 1000"
            if any(not ("a" <= ch <= "z") for ch in line):
                return False, "alphabet: names must contain lowercase English letters only"

        if normalized[0] == normalized[1]:
            return False, "distinctness: names must be different"

        return True, ""
    except Exception:
        return False, "format: malformed input"
