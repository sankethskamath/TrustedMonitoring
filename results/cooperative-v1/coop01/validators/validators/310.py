import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*(?:\r?\n)?", input_text)
    if match is None:
        return False, "format: expected exactly two integers on one line"

    limit = "1000000000000000000"
    values = []
    for name, raw in zip(("n", "k"), match.groups()):
        normalized = raw.lstrip("0") or "0"
        if len(normalized) > len(limit) or (
            len(normalized) == len(limit) and normalized > limit
        ):
            return False, f"range: {name} must be at most 10^18"
        value = int(normalized)
        if value < 1:
            return False, f"range: {name} must be at least 1"
        values.append(value)

    return True, ""
