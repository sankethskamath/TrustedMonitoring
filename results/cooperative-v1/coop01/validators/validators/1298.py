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

        match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]*", lines[0])
        if match is None:
            return False, "format: first line must contain one ASCII integer"
        n = int(match.group(1))
        if not 1 <= n <= 200000:
            return False, "range: n must be between 1 and 200000"

        s = lines[1]
        if re.fullmatch(r"[01]+", s) is None:
            return False, "alphabet: string must contain only 0 and 1"
        if len(s) != n:
            return False, "count: string length must equal n"

        return True, ""
    except Exception:
        return False, "format: malformed input"
