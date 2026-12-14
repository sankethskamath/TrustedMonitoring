def validate(input_text: str) -> tuple[bool, str]:
    import re

    whitespace = " \t\r\n\v\f"
    pattern = rf"[{whitespace}]*[+-]?[0-9]+(?:[{whitespace}]+[+-]?[0-9]+){{3}}[{whitespace}]*"
    if re.fullmatch(pattern, input_text) is None:
        return False, "format: expected exactly four ASCII integers"

    tokens = re.findall(r"[+-]?[0-9]+", input_text)
    values = []
    for token in tokens:
        digits = token.lstrip("+-").lstrip("0") or "0"
        negative = token.startswith("-")
        if negative or len(digits) > 1 or digits == "0":
            return False, "range: coordinates must be from 1 to 8"
        value = int(digits)
        if not 1 <= value <= 8:
            return False, "range: coordinates must be from 1 to 8"
        values.append(value)

    if values[0] == values[2] and values[1] == values[3]:
        return False, "distinctness: starting and final fields must differ"

    return True, ""
