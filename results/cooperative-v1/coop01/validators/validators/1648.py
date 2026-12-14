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

    values = []
    for token in match.groups():
        significant = token.lstrip("0") or "0"
        if len(significant) > 4:
            return False, "range: N and K must be at most 2000"
        values.append(int(significant))

    n, k = values
    if not (1 <= k <= n <= 2000):
        return False, "range: require 1 <= K <= N <= 2000"
    return True, ""
