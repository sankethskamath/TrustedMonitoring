def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    line = input_text
    if line.endswith("\r\n"):
        line = line[:-2]
    elif line.endswith("\n"):
        line = line[:-1]

    if "\n" in line or "\r" in line:
        return False, "format: expected exactly one line"

    if any(not ("0" <= c <= "9" or c in " \t") for c in line):
        return False, "format: expected ASCII integers separated by whitespace"

    fields = line.split()
    if len(fields) != 4:
        return False, "count: expected four integers"

    try:
        n, k, m, d = (int(field) for field in fields)
    except Exception:
        return False, "format: malformed integer"

    if not (2 <= n <= 10**18):
        return False, "range: n must be between 2 and 10^18"
    if not (2 <= k <= n):
        return False, "range: k must be between 2 and n"
    if not (1 <= m <= n):
        return False, "range: M must be between 1 and n"
    if not (1 <= d <= min(n, 1000)):
        return False, "range: D must be between 1 and min(n, 1000)"
    if m * d * k < n:
        return False, "promise: M*D*k must be at least n"

    return True, ""
