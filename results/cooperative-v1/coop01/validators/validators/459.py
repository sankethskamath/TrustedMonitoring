import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected one input line"

    if not re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", text):
        return False, "format: expected ASCII integers separated by spaces or tabs"

    tokens = re.findall(r"[0-9]+", text)
    if len(tokens) != 24:
        return False, "count: expected exactly 24 integers"

    counts = [0] * 7
    for token in tokens:
        normalized = token.lstrip("0") or "0"
        if len(normalized) != 1 or normalized < "1" or normalized > "6":
            return False, "range: each color must be from 1 to 6"
        counts[ord(normalized) - ord("0")] += 1

    if any(counts[color] != 4 for color in range(1, 7)):
        return False, "count: each color must occur exactly four times"

    return True, ""
