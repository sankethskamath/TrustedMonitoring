def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "" and text.endswith("\n"):
        lines.pop()

    integer = r"[+-]?[0-9]+"
    header = re.fullmatch(
        rf"[ \t]*({integer})[ \t]+({integer})[ \t]*", lines[0]
    ) if lines else None
    if header is None:
        return False, "format: expected n and k on the first line"

    try:
        n, k = int(header.group(1)), int(header.group(2))
    except ValueError:
        return False, "format: invalid integer"

    if not (1 <= n <= 100000 and 1 <= k <= 100000):
        return False, "range: n and k must be in [1, 100000]"
    if len(lines) != n + 1:
        return False, "count: expected exactly n segment lines"

    segments = []
    segment_line = re.compile(
        rf"[ \t]*({integer})[ \t]+({integer})[ \t]*"
    )
    for line in lines[1:]:
        match = segment_line.fullmatch(line)
        if match is None:
            return False, "format: each segment line must contain two integers"
        try:
            left, right = int(match.group(1)), int(match.group(2))
        except ValueError:
            return False, "format: invalid segment integer"
        if not (-100000 <= left <= right <= 100000):
            return False, "range: segment endpoints must satisfy -100000 <= l <= r <= 100000"
        segments.append((left, right))

    segments.sort()
    for i in range(1, n):
        if segments[i - 1][1] >= segments[i][0]:
            return False, "structure: segments must be pairwise disjoint"

    return True, ""
