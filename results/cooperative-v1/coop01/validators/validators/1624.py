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

        if re.fullmatch(r"[ \t]*[0-9]+[ \t]*", lines[0]) is None:
            return False, "format: first line must contain one ASCII integer"

        n_digits = lines[0].strip(" \t").lstrip("0")
        n = int(n_digits) if n_digits and len(n_digits) <= 6 else 0
        if n < 2 or n > 300_000 or n % 2 != 0:
            return False, "range: n must be even and between 2 and 300000"

        if re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", lines[1]) is None:
            return False, "format: second line must contain ASCII integers"

        tokens = lines[1].split()
        if len(tokens) != n:
            return False, "count: expected exactly n integers on the second line"

        for token in tokens:
            digits = token.lstrip("0")
            value = int(digits) if digits and len(digits) <= 5 else 0
            if value < 1 or value > 10_000:
                return False, "range: each integer must be between 1 and 10000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
