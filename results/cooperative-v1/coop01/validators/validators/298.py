def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", text)
    if match is None:
        return False, "format: expected exactly two integers on one line"

    n, k = map(int, match.groups())
    if not (1 <= n <= 10**18 and 1 <= k <= 10**18):
        return False, "range: n and k must be between 1 and 10^18"
    if k > n:
        return False, "range: k must not exceed n"

    return True, ""
