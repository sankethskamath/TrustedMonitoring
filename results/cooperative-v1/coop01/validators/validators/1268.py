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
        return False, "format: expected exactly three lines"

    def tokens(line: str) -> list[str] | None:
        stripped = line.strip(" \t")
        if not stripped:
            return None
        parts = stripped.split()
        if any(not part.isascii() or not part.lstrip("-").isdigit() for part in parts):
            return None
        return parts

    parsed = [tokens(line) for line in lines]
    if any(parts is None for parts in parsed):
        return False, "format: expected ASCII integer tokens"

    first, second, third = parsed
    if len(first) != 1:
        return False, "format: first line must contain one integer"

    n = int(first[0])
    if not 2 <= n <= 100_000:
        return False, "range: n must be between 2 and 100000"
    if len(second) != n or len(third) != n:
        return False, "count: expected n volumes and n capacities"

    volumes = [int(value) for value in second]
    capacities = [int(value) for value in third]

    for i, volume in enumerate(volumes):
        if not 0 <= volume <= 10**9:
            return False, "range: volume must be between 0 and 1000000000"
        capacity = capacities[i]
        if not 0 <= capacity <= 10**9:
            return False, "range: capacity must be between 0 and 1000000000"
        if volume > capacity:
            return False, "promise: volume exceeds its can capacity"

    return True, ""
