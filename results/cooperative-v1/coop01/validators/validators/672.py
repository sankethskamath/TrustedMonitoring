import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text
        if text.endswith("\r\n"):
            text = text[:-2]
        elif text.endswith("\n"):
            text = text[:-1]

        match = re.fullmatch(r"([0-9]+) +([0-9]+)", text)
        if match is None:
            return False, "format: expected two space-separated integers on one line"

        a, b = map(int, match.groups())
        if not (0 <= a <= 10**9 and 0 <= b <= 10**9):
            return False, "range: a and b must be between 0 and 10^9"
        return True, ""
    except Exception:
        return False, "format: malformed input"
