def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if not lines:
        return False, "format: missing line count"

    def bounded_ascii_integer(token: str, maximum: int):
        if not token or any(ch < "0" or ch > "9" for ch in token):
            return None
        significant = token.lstrip("0") or "0"
        limit = str(maximum)
        if len(significant) > len(limit):
            return maximum + 1
        value = int(significant)
        return value

    line_count = bounded_ascii_integer(lines[0], 100000)
    if line_count is None:
        return False, "format: invalid line count"
    if not 1 <= line_count <= 100000:
        return False, "range: line count must be from 1 to 100000"
    if len(lines) != line_count + 1:
        return False, "count: number of command lines does not match line count"

    stack = []
    for command in lines[1:]:
        if command == "add":
            continue
        if command == "end":
            if not stack:
                return False, "structure: end has no matching for"
            stack.pop()
            continue
        if command.startswith("for "):
            value = bounded_ascii_integer(command[4:], 100)
            if value is None:
                return False, "format: invalid for command"
            if not 1 <= value <= 100:
                return False, "range: for count must be from 1 to 100"
            stack.append(value)
            continue
        return False, "format: invalid command"

    if stack:
        return False, "structure: for command has no matching end"
    return True, ""
