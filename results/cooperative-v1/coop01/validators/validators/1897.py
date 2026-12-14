def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, 'format: input must be text'

    s = input_text
    if s.endswith('\r\n'):
        s = s[:-2]
    elif s.endswith('\n'):
        s = s[:-1]

    if '\n' in s or '\r' in s:
        return False, 'format: expected exactly one line'
    if not s:
        return False, 'count: title must contain at least one letter'
    if len(s) > 500_000:
        return False, 'range: title is too long'
    if any(not ('A' <= c <= 'Z') for c in s):
        return False, 'alphabet: title must contain only uppercase Latin letters'

    return True, ''
