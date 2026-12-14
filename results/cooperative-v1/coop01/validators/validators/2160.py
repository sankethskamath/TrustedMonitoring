import re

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

        parsed = []
        for line in lines:
            stripped = line.strip(" \t")
            if not stripped:
                return False, "format: empty line"
            tokens = re.split(r"[ \t]+", stripped)
            if any(re.fullmatch(r"[0-9]+", token) is None for token in tokens):
                return False, "format: expected ASCII decimal integers"
            parsed.append([int(token) for token in tokens])

        if len(parsed[0]) != 2:
            return False, "format: first line must contain two integers"

        n, k = parsed[0]
        if not (1 <= n <= 10**5 and 1 <= k <= 10**5):
            return False, "range: n and k must be between 1 and 100000"

        if len(parsed[1]) != k:
            return False, "count: expected exactly k question positions"

        if any(not (1 <= x <= n) for x in parsed[1]):
            return False, "range: question positions must be between 1 and n"

        return True, ""
    except Exception:
        return False, "format: malformed input"
