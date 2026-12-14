def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        s = input_text
        if s.endswith("\n"):
            s = s[:-1]
            if s.endswith("\r"):
                s = s[:-1]

        if "\n" in s or "\r" in s:
            return False, "format: expected exactly one line"
        if not s:
            return False, "count: string length must be at least 1"
        if len(s) > 100_000:
            return False, "count: string length exceeds 100000"
        if any(c not in "LRUD" for c in s):
            return False, "alphabet: expected only L, R, U, or D"

        return True, ""
    except Exception:
        return False, "format: malformed input"
