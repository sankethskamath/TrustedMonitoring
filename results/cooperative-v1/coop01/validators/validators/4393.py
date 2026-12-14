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

    n_token = lines[0].strip(" \t")
    if not n_token or any(ch < "0" or ch > "9" for ch in n_token):
        return False, "format: expected an ASCII integer"

    n = int(n_token)
    if not 1 <= n <= 55:
        return False, "range: encrypted string length must be between 1 and 55"

    t = lines[1]
    if len(t) != n:
        return False, "count: encrypted string length does not match n"
    if any(ch < "a" or ch > "z" for ch in t):
        return False, "alphabet: encrypted string must contain lowercase Latin letters"

    pos = 0
    block = 1
    while pos < n:
        if pos + block > n:
            return False, "promise: encrypted string has no valid decryption"
        ch = t[pos]
        if any(t[i] != ch for i in range(pos, pos + block)):
            return False, "promise: encrypted string has no valid decryption"
        pos += block
        block += 1

    return True, ""
