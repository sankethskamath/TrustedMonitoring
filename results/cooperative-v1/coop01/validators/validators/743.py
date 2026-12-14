def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if any(ord(ch) > 127 or (ord(ch) < 32 and ch not in "\n\t") for ch in text):
            return False, "format: invalid character"

        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        token_pattern = re.compile(r"[0-9]+\Z")
        n_tokens = re.findall(r"[^ \t]+", lines[0])
        if len(n_tokens) != 1 or not token_pattern.fullmatch(n_tokens[0]):
            return False, "format: first line must contain one integer"
        n = int(n_tokens[0])
        if not 2 <= n <= 100:
            return False, "range: n must be between 2 and 100"

        values = re.findall(r"[^ \t]+", lines[1])
        if len(values) != n:
            return False, "count: second line must contain exactly n integers"
        if any(not token_pattern.fullmatch(value) for value in values):
            return False, "format: invalid integer"
        if any(not 1 <= int(value) <= 100 for value in values):
            return False, "range: each integer must be between 1 and 100"

        return True, ""
    except Exception:
        return False, "format: malformed input"
