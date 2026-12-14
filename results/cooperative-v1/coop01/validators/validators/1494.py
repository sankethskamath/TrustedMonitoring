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

    for i, line in enumerate(lines):
        if not line or not (1 <= len(line) <= (2000 if i == 0 else 500)):
            return False, 'range: string length out of bounds'
        if any(ch < 'a' or ch > 'z' for ch in line):
            return False, 'alphabet: strings must contain only lowercase English letters'

    return True, ''
