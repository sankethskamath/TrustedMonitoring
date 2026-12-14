def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    s = input_text
    if s.endswith("\n"):
        s = s[:-1]
        if s.endswith("\r"):
            s = s[:-1]

    if "\n" in s or "\r" in s:
        return False, "format: expected exactly one line"
    if any(ch < "a" or ch > "z" for ch in s):
        return False, "alphabet: expected lowercase Latin letters only"
    if not 1 <= len(s) <= 200000:
        return False, "range: string length must be between 1 and 200000"

    return True, ""
