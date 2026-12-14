def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "" and text.endswith("\n"):
            lines.pop()
        if not lines:
            return False, "format: missing test count"

        first = lines[0].strip(" \t")
        if not first or any(ch < "0" or ch > "9" for ch in first):
            return False, "format: invalid test count"
        t = int(first)
        if not 1 <= t <= 1000:
            return False, "range: test count must be 1..1000"
        if len(lines) != t + 1:
            return False, "count: expected exactly one string per test case"

        for i, line in enumerate(lines[1:], 1):
            s = line.strip(" \t")
            if not s:
                return False, f"format: missing string on test case {i}"
            if any(ch not in "01" for ch in s):
                return False, f"alphabet: invalid character on test case {i}"
            if not 1 <= len(s) <= 100:
                return False, f"range: string length on test case {i} must be 1..100"

        return True, ""
    except Exception:
        return False, "format: malformed input"
