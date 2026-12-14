def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 3:
            return False, "format: expected exactly three lines"

        def integer_tokens(line: str) -> list[str] | None:
            if any(ch not in "0123456789 \t" for ch in line):
                return None
            tokens = line.split()
            if not tokens or any(not token.isascii() or not token.isdigit() for token in tokens):
                return None
            return tokens

        first = integer_tokens(lines[0])
        if first is None or len(first) != 1:
            return False, "format: first line must contain one integer"
        n = int(first[0])
        if not 1 <= n <= 1000:
            return False, "range: n must be between 1 and 1000"

        s = lines[1]
        if len(s) != n or any(ch < "a" or ch > "z" for ch in s):
            return False, "alphabet: message must be n lowercase English letters"

        limits = integer_tokens(lines[2])
        if limits is None or len(limits) != 26:
            return False, "count: third line must contain exactly 26 integers"
        if any(not 1 <= int(value) <= 1000 for value in limits):
            return False, "range: each character limit must be between 1 and 1000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
