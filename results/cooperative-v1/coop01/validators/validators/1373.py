import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", text)
    if match is None:
        return False, "format: expected N K on one line"

    n_text, k_text = match.groups()
    if len(n_text) > 6 or len(k_text) > 6:
        return False, "range: N or K is out of bounds"

    n, k = int(n_text), int(k_text)
    if not 1 <= n <= 200000:
        return False, "range: N must be between 1 and 200000"
    if not 1 <= k <= n + 1:
        return False, "range: K must be between 1 and N+1"

    return True, ""
