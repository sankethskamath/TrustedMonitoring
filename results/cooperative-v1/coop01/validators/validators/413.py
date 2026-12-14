def validate(input_text: str) -> tuple[bool, str]:
    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    parts = text.split(" ")
    if len(parts) != 2 or not all(part and all("0" <= ch <= "9" for ch in part) for part in parts):
        return False, "format: expected two ASCII integers separated by one space"

    values = []
    for part in parts:
        canonical = part.lstrip("0") or "0"
        if len(canonical) > 5:
            return False, "range: each integer must be between 1 and 10000"
        value = int(canonical)
        if not 1 <= value <= 10000:
            return False, "range: each integer must be between 1 and 10000"
        values.append(value)

    if values[0] == values[1]:
        return False, "distinctness: the integers must be distinct"
    return True, ""
