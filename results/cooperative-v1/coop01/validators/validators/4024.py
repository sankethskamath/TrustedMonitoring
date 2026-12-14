def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    first = lines[0]
    tokens = []
    i = 0
    while i < len(first):
        while i < len(first) and first[i] in " \t":
            i += 1
        if i == len(first):
            break
        start = i
        while i < len(first) and first[i] not in " \t":
            i += 1
        tokens.append(first[start:i])

    if len(tokens) != 2:
        return False, "format: expected two integers on the first line"
    if any(not token or any(ch < "0" or ch > "9" for ch in token) for token in tokens):
        return False, "format: integers must use ASCII decimal digits"

    n, k = map(int, tokens)
    if not (1 <= n <= 100 and 1 <= k <= 100):
        return False, "range: n and k must be between 1 and 100"

    s = lines[1]
    if any(ch < "a" or ch > "z" for ch in s):
        return False, "alphabet: s must contain only lowercase Latin letters"
    if len(s) != n:
        return False, "count: string length must equal n"

    return True, ""
