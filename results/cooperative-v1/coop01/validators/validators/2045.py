def validate(input_text: str) -> tuple[bool, str]:
    try:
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

        n_text = lines[0]
        if not n_text or any(c < "0" or c > "9" for c in n_text):
            return False, "format: invalid word count"
        n = int(n_text)
        if not 1 <= n <= 100_000:
            return False, "range: word count must be from 1 to 100000"

        sentence = lines[1]
        if not sentence:
            return False, "count: missing words"
        words = sentence.split(" ")
        if len(words) != n:
            return False, "count: number of words does not match n"
        if any(not word for word in words):
            return False, "format: words must be separated by single spaces"

        total_length = 0
        for word in words:
            for c in word:
                if not (
                    "A" <= c <= "Z"
                    or "a" <= c <= "z"
                    or "0" <= c <= "9"
                ):
                    return False, "alphabet: invalid character in word"
            total_length += len(word)

        if total_length > 1_000_000:
            return False, "range: total word length exceeds 1000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
