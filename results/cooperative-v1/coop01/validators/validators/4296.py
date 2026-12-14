def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text
        if text.endswith("\n"):
            text = text[:-1]
            if text.endswith("\r"):
                text = text[:-1]

        import re
        if re.fullmatch(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+){2}[ \t]*", text) is None:
            return False, "format: expected exactly three integers on one line"

        values = [int(token) for token in text.split()]
        if any(value < 1 or value > 13 for value in values):
            return False, "range: each integer must be from 1 to 13"

        return True, ""
    except Exception:
        return False, "format: malformed input"
