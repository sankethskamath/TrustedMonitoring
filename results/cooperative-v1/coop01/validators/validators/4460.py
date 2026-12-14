import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        lines = input_text.splitlines()
        if len(lines) != 1:
            return False, "format: expected exactly one input line"

        tokens = lines[0].split()
        if len(tokens) != 5:
            return False, "count: expected five values"

        if any(re.fullmatch(r"[+-]?[0-9]+", token) is None for token in tokens):
            return False, "format: values must be integers"

        values = [int(token) for token in tokens]
        zeros = [i for i, value in enumerate(values, 1) if value == 0]
        if len(zeros) != 1:
            return False, "promise: expected exactly one assigned zero"

        assigned = zeros[0]
        if any(value != i for i, value in enumerate(values, 1) if i != assigned):
            return False, "promise: unassigned variables must retain their initial values"

        return True, ""
    except Exception:
        return False, "format: malformed input"
