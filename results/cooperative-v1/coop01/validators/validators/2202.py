def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, 'format: input must be text'
    text = input_text.replace('\r\n', '\n')
    if '\r' in text:
        return False, 'format: invalid line ending'
    if text.endswith('\n'):
        text = text[:-1]
    lines = text.split('\n')
    if len(lines) != 2:
        return False, 'format: expected exactly two lines'

    pattern = r'[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*'
    import re
    if any(re.fullmatch(pattern, line) is None for line in lines):
        return False, 'format: expected space-separated ASCII integers'

    first = lines[0].split()
    second = lines[1].split()
    if len(first) != 2:
        return False, 'count: first line must contain exactly two integers'
    if len(second) != int(first[0]):
        return False, 'count: second line must contain exactly N integers'

    n, p = map(int, first)
    if not 2 <= n <= 100000:
        return False, 'range: N must be from 2 to 100000'
    if not 2 <= p <= 10000:
        return False, 'range: p must be from 2 to 10000'
    for value in second:
        if not 1 <= int(value) <= 1000000:
            return False, 'range: sequence elements must be from 1 to 1000000'
    return True, ''
