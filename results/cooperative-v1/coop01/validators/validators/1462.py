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

        match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", lines[0])
        if match is None:
            return False, "format: expected two ASCII integers"

        try:
            n = int(match.group(1))
            k = int(match.group(2))
        except ValueError:
            return False, "range: integer is too large"

        if not (1 <= k <= n <= 10**5):
            return False, "range: require 1 <= k <= n <= 10^5"

        cards = lines[1]
        if len(cards) != n:
            return False, "count: number of cards must equal n"
        if any(not ("A" <= ch <= "Z") for ch in cards):
            return False, "alphabet: cards must contain only uppercase ASCII letters"

        return True, ""
    except Exception:
        return False, "format: malformed input"
