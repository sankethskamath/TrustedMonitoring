def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 2:
        return False, "format: expected exactly two lines"

    n_text, moves = lines
    if not n_text or any(ch < "0" or ch > "9" for ch in n_text):
        return False, "format: n must be an ASCII integer"

    significant = n_text.lstrip("0")
    if not significant:
        n = 0
    elif len(significant) > 6:
        return False, "range: n must be between 1 and 200000"
    else:
        n = int(significant)

    if not 1 <= n <= 200000:
        return False, "range: n must be between 1 and 200000"
    if len(moves) != n:
        return False, "count: movement string length must equal n"
    if any(ch not in "LRUD" for ch in moves):
        return False, "alphabet: movements must contain only L, R, U, or D"

    return True, ""
