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
        if len(lines) != 3:
            return False, "format: expected exactly three lines"

        match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", lines[0])
        if match is None:
            return False, "format: expected two ASCII integers"

        values = []
        for token in match.groups():
            value = 0
            for char in token:
                value = value * 10 + ord(char) - ord("0")
                if value > 200000:
                    return False, "range: n and m must be between 1 and 200000"
            if value < 1:
                return False, "range: n and m must be between 1 and 200000"
            values.append(value)

        n, m = values
        s, t = lines[1], lines[2]

        if len(s) != n:
            return False, "count: s length does not equal n"
        if any(not ("a" <= char <= "z" or char == "*") for char in s):
            return False, "alphabet: s must contain lowercase Latin letters and at most one *"
        if s.count("*") > 1:
            return False, "count: s may contain at most one *"

        if len(t) != m:
            return False, "count: t length does not equal m"
        if any(not ("a" <= char <= "z") for char in t):
            return False, "alphabet: t must contain only lowercase Latin letters"

        return True, ""
    except Exception:
        return False, "format: malformed input"
