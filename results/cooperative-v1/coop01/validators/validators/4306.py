import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text
        if text.endswith("\r\n"):
            text = text[:-2]
        elif text.endswith("\n"):
            text = text[:-1]

        if "\n" in text or "\r" in text:
            return False, "format: expected exactly one input line"

        match = re.fullmatch(r"([0-9]+)[ \t]+([0-9]+)[ \t]+([0-9]+)[ \t]+([0-9]+)", text)
        if match is None:
            return False, "format: expected four ASCII integers on one line"

        a, b, c, d = map(int, match.groups())
        if not (0 <= a < b <= 100 and 0 <= c < d <= 100):
            return False, "range: require 0<=A<B<=100 and 0<=C<D<=100"

        return True, ""
    except Exception:
        return False, "format: malformed input"
