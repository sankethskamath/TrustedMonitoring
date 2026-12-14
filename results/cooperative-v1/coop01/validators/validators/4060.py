def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        # Accept LF and CRLF line endings, but not stray carriage returns.
        if "\r" in input_text:
            i = 0
            while i < len(input_text):
                if input_text[i] == "\r":
                    if i + 1 >= len(input_text) or input_text[i + 1] != "\n":
                        return False, "format: invalid line ending"
                    i += 2
                else:
                    i += 1
            input_text = input_text.replace("\r\n", "\n")

        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        number = lines[0].strip(" \t")
        if not number or any(ch < "0" or ch > "9" for ch in number):
            return False, "format: expected one ASCII integer"

        n = 0
        for ch in number:
            n = min(1_000_001, n * 10 + ord(ch) - ord("0"))
        if not 1 <= n <= 1_000_000:
            return False, "range: n must be between 1 and 1000000"

        s = lines[1]
        if len(s) != n:
            return False, "count: bracket sequence length must equal n"
        if any(ch not in "()" for ch in s):
            return False, "alphabet: bracket sequence must contain only '(' and ')'"

        return True, ""
    except Exception:
        return False, "format: malformed input"
