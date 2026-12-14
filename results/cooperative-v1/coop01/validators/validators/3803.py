def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 3:
        return False, "count: expected exactly three lines"

    for line in lines:
        fields = line.split(" ")
        if len(fields) != 3 or any(not field for field in fields):
            return False, "format: each line must contain three space-separated integers"

        for field in fields:
            if any(ch < "0" or ch > "9" for ch in field):
                return False, "format: expected ASCII integers"

            value = field.lstrip("0") or "0"
            if len(value) > 3 or (len(value) == 3 and value > "100"):
                return False, "range: each integer must be between 1 and 100"
            if value == "0":
                return False, "range: each integer must be between 1 and 100"

    return True, ""
