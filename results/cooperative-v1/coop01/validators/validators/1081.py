import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]*(?:\r?\n)?", input_text)
        if match is None:
            return False, "format: expected one integer"
        value = int(match.group(1))
        if not 1 <= value <= 99:
            return False, "range: integer must be between 1 and 99"
        return True, ""
    except Exception:
        return False, "format: malformed input"
