def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, 'format: input must be text'

    text = input_text
    if text.endswith('\r\n'):
        text = text[:-2]
    elif text.endswith('\n'):
        text = text[:-1]

    if '\n' in text or '\r' in text:
        return False, 'format: expected exactly one line'

    if not text:
        return False, 'range: name must be non-empty'
    if len(text) > 100:
        return False, 'range: name length exceeds 100'
    if any(ch < 'a' or ch > 'z' for ch in text):
        return False, 'alphabet: name must contain only lowercase English letters'

    return True, ''
