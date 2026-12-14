def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    word = input_text
    if word.endswith("\n"):
        word = word[:-1]
        if word.endswith("\r"):
            word = word[:-1]

    if "\n" in word or "\r" in word:
        return False, "format: expected a single line"
    if not word:
        return False, "format: word must be non-empty"
    if len(word) > 1000:
        return False, "range: word length exceeds 1000"
    if any(not ("A" <= ch <= "Z" or "a" <= ch <= "z") for ch in word):
        return False, "alphabet: word must contain only English letters"

    return True, ""
