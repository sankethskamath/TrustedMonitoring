def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    if input_text.endswith("\r\n"):
        word = input_text[:-2]
    elif input_text.endswith("\n"):
        word = input_text[:-1]
    else:
        word = input_text

    if "\r" in word or "\n" in word:
        return False, "format: expected exactly one input line"
    if not word or any(ch < "a" or ch > "z" for ch in word):
        return False, "alphabet: expected a nonempty string of lowercase English letters"
    if not 1 <= len(word) <= 50:
        return False, "range: string length must be between 1 and 50"

    return True, ""
