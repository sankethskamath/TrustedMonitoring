import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text.replace("\r\n", "\n")
        if text.endswith("\n"):
            text = text[:-1]
        if "\n" in text:
            return False, "format: expected exactly one line"
        if re.fullmatch(r"[ \t]*[0-9]+[ \t]*", text) is None:
            return False, "format: expected one ASCII integer"
        n = int(text.strip())
        if not 3 <= n <= 54321:
            return False, "range: n must be between 3 and 54321"
        return True, ""
    except Exception:
        return False, "format: malformed input"
