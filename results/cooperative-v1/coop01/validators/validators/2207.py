def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if not lines or not lines[0]:
        return False, "format: missing dimensions"

    import re

    match = re.fullmatch(r"([0-9]+) +([0-9]+)", lines[0])
    if match is None:
        return False, "format: expected two space-separated integers"

    try:
        rows, cols = int(match.group(1)), int(match.group(2))
    except ValueError:
        return False, "range: dimensions are too large"

    if not (1 <= rows <= 100 and 1 <= cols <= 100):
        return False, "range: dimensions must be between 1 and 100"
    if len(lines) != rows + 1:
        return False, "count: expected exactly R grid rows"

    occupied = [False] * cols
    seen_brick = [False] * cols
    any_brick = False

    for line in lines[1:]:
        if len(line) != cols:
            return False, "format: grid row has incorrect length"
        for c, cell in enumerate(line):
            if cell not in "B.":
                return False, "alphabet: grid rows may contain only B and ."
            if cell == "B":
                any_brick = True
                occupied[c] = True
                seen_brick[c] = True
            elif seen_brick[c]:
                return False, "structure: a brick is floating above an empty cell"

    if not any_brick:
        return False, "promise: the wall must contain at least one brick"

    segments = 0
    in_segment = False
    for has_brick in occupied:
        if has_brick and not in_segment:
            segments += 1
        in_segment = has_brick

    return True, ""
