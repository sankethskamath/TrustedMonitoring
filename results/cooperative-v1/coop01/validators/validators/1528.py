import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        match = re.fullmatch(r"([0-9]+)[ \t]+([0-9]+)(?:\r?\n)?", input_text)
        if match is None:
            return False, "format: expected N X on one line"

        n = int(match.group(1))
        x = int(match.group(2))

        if not 1 <= n <= 50:
            return False, "range: N must be between 1 and 50"

        layers = 1
        for _ in range(n):
            layers = 2 * layers + 3

        if not 1 <= x <= layers:
            return False, "range: X must be between 1 and the burger's total layers"

        return True, ""
    except Exception:
        return False, "format: malformed input"
