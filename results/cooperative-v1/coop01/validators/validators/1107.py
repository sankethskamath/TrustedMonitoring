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

    n_text = lines[0].strip(" \t")
    if not n_text or any(ch < "0" or ch > "9" for ch in n_text):
        return False, "format: expected one decimal integer on the first line"

    n = int(n_text)
    if not 4 <= n <= 2000:
        return False, "range: n must be between 4 and 2000"

    moves = lines[1]
    if not 1 <= len(moves) <= 2000:
        return False, "range: the number of turns must be between 1 and 2000"
    if any(ch not in "ab" for ch in moves):
        return False, "alphabet: moves must contain only 'a' and 'b'"

    return True, ""
