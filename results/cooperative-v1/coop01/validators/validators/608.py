import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        def fields(line: str) -> list[str]:
            stripped = line.strip(" \t")
            return re.split(r"[ \t]+", stripped) if stripped else []

        first = fields(lines[0])
        if len(first) != 1 or not first[0].isascii() or not first[0].isdigit():
            return False, "format: first line must contain one ASCII integer"

        n = int(first[0])
        if not 3 <= n <= 1000:
            return False, "range: n must be between 3 and 1000"

        scores = fields(lines[1])
        if len(scores) != n:
            return False, "count: expected exactly n scores"

        for score in scores:
            if not score.isascii() or not score.isdigit():
                return False, "format: scores must be ASCII integers"
            if not 1 <= int(score) <= 5:
                return False, "range: scores must be between 1 and 5"

        return True, ""
    except Exception:
        return False, "format: malformed input"
