def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    if not lines or not lines[0] or any(c < "0" or c > "9" for c in lines[0]):
        return False, "format: expected an ASCII integer on the first line"

    try:
        t = int(lines[0])
    except (ValueError, OverflowError):
        return False, "format: invalid test case count"

    if not 1 <= t <= 100:
        return False, "range: test case count must be between 1 and 100"
    if len(lines) != t + 1:
        return False, "count: expected exactly one line per test case"

    for i, s in enumerate(lines[1:], 1):
        if not s or any(c not in "01" for c in s):
            return False, f"alphabet: test case {i} must contain only 0 and 1"
        if len(s) > 100:
            return False, f"range: test case {i} is longer than 100 characters"

    return True, ""
