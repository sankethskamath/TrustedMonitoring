def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        if not lines:
            return False, "format: missing test count"

        count_line = lines[0]
        stripped = count_line.strip(" \t")
        if not stripped or any(ch < "0" or ch > "9" for ch in stripped):
            return False, "format: invalid test count"
        t = int(stripped)
        if not 1 <= t <= 100:
            return False, "range: test count must be between 1 and 100"

        if len(lines) != 1 + 2 * t:
            return False, "count: expected exactly two lines per test case"

        for i in range(t):
            p, h = lines[1 + 2 * i], lines[2 + 2 * i]
            for name, value in (("password", p), ("hash", h)):
                if not value:
                    return False, f"format: test case {i + 1} has an empty {name}"
                if len(value) > 100:
                    return False, f"range: test case {i + 1} {name} exceeds 100 characters"
                if any(ch < "a" or ch > "z" for ch in value):
                    return False, f"alphabet: test case {i + 1} {name} must contain lowercase Latin letters"

        return True, ""
    except Exception:
        return False, "format: malformed input"
