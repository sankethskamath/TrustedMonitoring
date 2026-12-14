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
    if not s:
        return False, "format: sum must be non-empty"
    if len(s) > 100:
        return False, "range: sum exceeds 100 characters"
    if any(ch not in "123+" for ch in s):
        return False, "alphabet: only digits 1, 2, 3 and plus signs are allowed"

    expect_digit = True
    for ch in s:
        if expect_digit:
            if ch not in "123":
                return False, "format: expected a summand"
        elif ch != "+":
            return False, "format: expected a plus sign"
        expect_digit = not expect_digit

    if expect_digit:
        return False, "format: sum cannot end with a plus sign"
    return True, ""
