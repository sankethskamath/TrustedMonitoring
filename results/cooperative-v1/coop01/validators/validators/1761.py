def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if not lines or not lines[0]:
        return False, "format: missing first line"

    n_text = lines[0].strip(" \t")
    if not n_text or any(ch < "0" or ch > "9" for ch in n_text):
        return False, "format: invalid integer"
    n = int(n_text)
    if not 1 <= n <= 100000:
        return False, "range: n must be between 1 and 100000"
    if len(lines) != n + 2:
        return False, "count: expected n words and one message line"

    total_length = 0
    for word in lines[1:n + 1]:
        if not word:
            return False, "format: words must be non-empty"
        if any(ch < "a" or ch > "z" for ch in word):
            return False, "alphabet: words must contain lowercase English letters only"
        total_length += len(word)
    if total_length > 100000:
        return False, "range: total word length exceeds 100000"

    message = lines[-1]
    if not message:
        return False, "format: message must be non-empty"
    if len(message) > 100000:
        return False, "range: message length exceeds 100000"
    if any(not ("a" <= ch <= "z" or "0" <= ch <= "9" or ch in "<>") for ch in message):
        return False, "alphabet: invalid character in message"

    return True, ""
