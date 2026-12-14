def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 3:
        return False, "format: expected exactly three lines"

    s, mask, k_line = lines
    if not s:
        return False, "format: string must be non-empty"
    if len(s) > 1500:
        return False, "range: string length exceeds 1500"
    if any(ch < "a" or ch > "z" for ch in s):
        return False, "alphabet: string must contain lowercase English letters"

    if len(mask) != 26:
        return False, "format: mask must contain exactly 26 characters"
    if any(ch not in "01" for ch in mask):
        return False, "alphabet: mask must contain only 0 and 1"

    k_token = k_line.strip(" \t")
    if not k_token or any(ch < "0" or ch > "9" for ch in k_token):
        return False, "format: expected one ASCII integer on the third line"

    significant = k_token.lstrip("0")
    if len(significant) > 4:
        return False, "range: k exceeds the string length"
    k = int(significant or "0")
    if k > len(s):
        return False, "range: k must be between 0 and the string length"

    return True, ""
