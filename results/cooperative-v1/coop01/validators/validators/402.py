def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    if input_text.endswith("\r\n"):
        line = input_text[:-2]
    elif input_text.endswith("\n"):
        line = input_text[:-1]
    else:
        line = input_text

    if "\n" in line or "\r" in line:
        return False, "format: expected exactly one input line"
    if any(ch not in "0123456789 \t" for ch in line):
        return False, "format: expected ASCII integers separated by whitespace"

    fields = line.split()
    if len(fields) != 2:
        return False, "count: expected exactly two integers"

    try:
        n, k = map(int, fields)
    except (ValueError, OverflowError):
        return False, "format: invalid integer"

    if not 1 <= n <= 10:
        return False, "range: n must be between 1 and 10"
    if not 1 <= k <= 240:
        return False, "range: k must be between 1 and 240"

    return True, ""
