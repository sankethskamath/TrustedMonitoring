def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text
        if text.endswith("\r\n"):
            text = text[:-2]
        elif text.endswith("\n"):
            text = text[:-1]

        if "\n" in text or "\r" in text:
            return False, "format: expected exactly one input line"

        import re

        fields = re.split(r"[ \t]+", text.strip(" \t"))
        if len(fields) != 4 or fields == [""]:
            return False, "count: expected four integers"
        if any(re.fullmatch(r"[0-9]+", field) is None for field in fields):
            return False, "format: fields must be ASCII integers"

        A, B, H, M = map(int, fields)
        if not (1 <= A <= 1000 and 1 <= B <= 1000):
            return False, "range: A and B must be from 1 to 1000"
        if not (0 <= H <= 11):
            return False, "range: H must be from 0 to 11"
        if not (0 <= M <= 59):
            return False, "range: M must be from 0 to 59"

        return True, ""
    except Exception:
        return False, "format: malformed input"
