def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected a single line"

    parts = text.split()
    if len(parts) != 4 or any(not part.isascii() or not part.isdigit() for part in parts):
        return False, "format: expected four space-separated integers"

    values = [int(part) for part in parts]
    if any(value < 1 or value > 1000 for value in values):
        return False, "range: each integer must be between 1 and 1000"

    return True, ""
