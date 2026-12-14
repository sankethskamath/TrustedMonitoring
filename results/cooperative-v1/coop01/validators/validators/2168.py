def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    integer = re.compile(r"[+-]?[0-9]+\Z")
    line_pattern = re.compile(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*\Z")

    def parse_integer(token: str) -> int | None:
        sign = 1
        digits = token
        if digits[0] in "+-":
            if digits[0] == "-":
                sign = -1
            digits = digits[1:]
        digits = digits.lstrip("0") or "0"
        if len(digits) > 10:
            return None
        return sign * int(digits)

    if not lines or not line_pattern.fullmatch(lines[0]):
        return False, "format: invalid company count line"
    first_tokens = lines[0].split()
    if len(first_tokens) != 1 or not integer.fullmatch(first_tokens[0]):
        return False, "format: company count line must contain one integer"

    n = parse_integer(first_tokens[0])
    if n is None or not 1 <= n <= 200_000:
        return False, "range: company count must be between 1 and 200000"
    if len(lines) != n + 1:
        return False, "count: expected exactly one description line per company"

    total_employees = 0
    for index, line in enumerate(lines[1:], 1):
        if not line_pattern.fullmatch(line):
            return False, f"format: invalid description line for company {index}"
        tokens = line.split()
        if not tokens or not integer.fullmatch(tokens[0]):
            return False, f"format: missing employee count for company {index}"

        m = parse_integer(tokens[0])
        if m is None or not 1 <= m <= 200_000:
            return False, f"range: employee count for company {index} must be between 1 and 200000"
        if len(tokens) != m + 1:
            return False, f"count: company {index} must have exactly {m} salaries"

        total_employees += m
        if total_employees > 200_000:
            return False, "count: total number of employees exceeds 200000"

        for token in tokens[1:]:
            salary = parse_integer(token)
            if salary is None or not 1 <= salary <= 1_000_000_000:
                return False, f"range: salaries for company {index} must be between 1 and 1000000000"

    return True, ""
