def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if not lines or lines[0] == "":
        return False, "format: missing first line"

    def parse_line(line: str):
        stripped = line.strip(" \t")
        if not stripped:
            return None
        parts = re.split(r"[ \t]+", stripped)
        values = []
        for part in parts:
            if not part or any(ch < "0" or ch > "9" for ch in part):
                return None
            digits = part.lstrip("0") or "0"
            if len(digits) > 3:
                values.append(1000)
            else:
                values.append(int(digits))
        return values

    first = parse_line(lines[0])
    if first is None or len(first) != 1:
        return False, "format: first line must contain one integer"
    n = first[0]
    if not 1 <= n <= 100:
        return False, "range: n must be between 1 and 100"

    if len(lines) != n + 2:
        return False, "format: expected exactly n+2 lines"

    queue_counts = parse_line(lines[1])
    if queue_counts is None:
        return False, "format: invalid queue-count line"
    if len(queue_counts) != n:
        return False, "count: queue-count line must contain n integers"
    if any(not 1 <= k <= 100 for k in queue_counts):
        return False, "range: each queue count must be between 1 and 100"

    for i, k in enumerate(queue_counts):
        items = parse_line(lines[i + 2])
        if items is None:
            return False, f"format: invalid item-count line for queue {i + 1}"
        if len(items) != k:
            return False, f"count: queue {i + 1} must contain k integers"
        if any(not 1 <= item <= 100 for item in items):
            return False, f"range: item counts in queue {i + 1} must be between 1 and 100"

    return True, ""


import re
