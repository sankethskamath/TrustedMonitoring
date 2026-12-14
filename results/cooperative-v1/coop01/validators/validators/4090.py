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

    count_line, words_line = lines
    if not count_line or any(c < "0" or c > "9" for c in count_line):
        return False, "format: expected an ASCII integer"

    digits = count_line.lstrip("0")
    if not digits:
        return False, "range: word count must be positive"
    if len(digits) > 3 or (len(digits) == 3 and digits > "300"):
        return False, "range: word count exceeds 300"
    n = int(digits)
    if n < 1:
        return False, "range: word count must be positive"

    if not words_line:
        return False, "format: missing words line"
    if len(words_line) > 100_000:
        return False, "range: text length exceeds 100000"

    words = words_line.split(" ")
    if any(not word for word in words):
        return False, "format: words must be separated by exactly one space"
    if len(words) != n:
        return False, "count: number of words does not match"

    for word in words:
        if any(c < "a" or c > "z" for c in word):
            return False, "alphabet: words must contain only lowercase Latin letters"

    return True, ""
