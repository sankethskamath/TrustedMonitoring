def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    if "\r" in input_text:
        # Accept CRLF line endings, but reject lone carriage returns.
        if input_text.replace("\r\n", "").find("\r") != -1:
            return False, "format: invalid line ending"
        input_text = input_text.replace("\r\n", "\n")

    if input_text.endswith("\n"):
        input_text = input_text[:-1]

    lines = input_text.split("\n")
    if not lines or not lines[0] or any(c < "0" or c > "9" for c in lines[0]):
        return False, "format: first line must be an integer"

    n = int(lines[0])
    if not 1 <= n <= 200_000:
        return False, "range: message count must be between 1 and 200000"
    if len(lines) != n + 1:
        return False, "count: expected exactly n recipient lines"

    for i, name in enumerate(lines[1:], 1):
        if not 1 <= len(name) <= 10:
            return False, f"range: recipient on line {i + 1} must have length 1 to 10"
        if any(c < "a" or c > "z" for c in name):
            return False, f"alphabet: invalid recipient on line {i + 1}"

    return True, ""
