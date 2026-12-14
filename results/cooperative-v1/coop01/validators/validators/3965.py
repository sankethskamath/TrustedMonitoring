import re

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

        if len(lines) < 2:
            return False, "format: missing header lines"

        integer_pattern = re.compile(r"[+-]?[0-9]+\Z")

        first = lines[0].strip(" \t")
        if not integer_pattern.fullmatch(first):
            return False, "format: first line must contain one integer"
        n = int(first)
        if not 1 <= n <= 100:
            return False, "range: n must be between 1 and 100"

        pattern_line = lines[1].strip(" \t")
        tokens = re.split(r"[ \t]+", pattern_line) if pattern_line else []
        if len(tokens) != n or any(not integer_pattern.fullmatch(t) for t in tokens):
            return False, "format: pattern line must contain exactly n integers"
        for token in tokens:
            p = int(token)
            if not 0 <= p <= 100:
                return False, "range: pattern values must be between 0 and 100"

        if len(lines) != n + 2:
            return False, "count: expected exactly n text lines"

        for line in lines[2:]:
            if not line or len(line) > 100:
                return False, "range: text lines must contain 1 to 100 characters"
            if not re.fullmatch(r"[a-z]+(?: [a-z]+)*", line):
                return False, "alphabet: text lines must contain lowercase words separated by single spaces"

        return True, ""
    except Exception:
        return False, "format: malformed input"
