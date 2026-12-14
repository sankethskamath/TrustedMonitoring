def validate(input_text: str) -> tuple[bool, str]:
    import re

    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 4:
        return False, "format: expected exactly four lines"

    def parse_line(line):
        if re.fullmatch(r"[0-9]+(?: +[0-9]+)*", line) is None:
            return None
        return re.findall(r"[0-9]+", line)

    first = parse_line(lines[0])
    if first is None or len(first) != 1:
        return False, "format: first line must contain one integer"

    n_text = first[0].lstrip("0") or "0"
    if len(n_text) > 6:
        return False, "range: n must be between 1 and 100000"
    n = int(n_text)
    if not 1 <= n <= 100000:
        return False, "range: n must be between 1 and 100000"

    for line in lines[1:3]:
        values = parse_line(line)
        if values is None:
            return False, "format: array line must contain space-separated integers"
        if len(values) != n:
            return False, "count: each array must contain exactly n integers"
        for value in values:
            normalized = value.lstrip("0") or "0"
            if len(normalized) > 10:
                return False, "range: array values must be between 1 and 1000000000"
            number = int(normalized)
            if not 1 <= number <= 1000000000:
                return False, "range: array values must be between 1 and 1000000000"

    last = parse_line(lines[3])
    if last is None or len(last) != 1:
        return False, "format: last line must contain one integer"
    m_text = last[0].lstrip("0") or "0"
    if len(m_text) > 10:
        return False, "range: m must be between 2 and 1000000007"
    m = int(m_text)
    if not 2 <= m <= 1000000007:
        return False, "range: m must be between 2 and 1000000007"

    return True, ""
