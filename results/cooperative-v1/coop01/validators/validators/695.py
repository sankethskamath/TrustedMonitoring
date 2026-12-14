def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    parts = text.split(" ")
    if len(parts) != 2 or any(not part or any(ch < "0" or ch > "9" for ch in part) for part in parts):
        return False, "format: expected two ASCII integers separated by one space"

    if any(int(part) > 32 for part in parts):
        return False, "range: each integer must be between 0 and 32"

    return True, ""
