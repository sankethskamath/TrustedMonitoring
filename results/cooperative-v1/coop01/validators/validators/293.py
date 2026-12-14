def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    s = input_text
    if s.endswith("\n"):
        s = s[:-1]
        if s.endswith("\r"):
            s = s[:-1]

    if "\n" in s or "\r" in s:
        return False, "format: expected exactly one input line"

    s = s.strip(" \t")
    if not s or any(c < "0" or c > "9" for c in s):
        return False, "format: expected a single ASCII integer"

    digits = s.lstrip("0") or "0"
    if len(digits) > 19 or (len(digits) == 19 and digits > "1000000000000000000"):
        return False, "range: x must be between 1 and 10^18"
    if digits == "0":
        return False, "range: x must be between 1 and 10^18"

    return True, ""
