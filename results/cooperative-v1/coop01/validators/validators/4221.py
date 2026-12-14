def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, 'format: input must be text'

    text = input_text
    if text.endswith('\n'):
        text = text[:-1]
        if text.endswith('\r'):
            text = text[:-1]

    if '\n' in text or '\r' in text:
        return False, 'format: expected exactly one input line'

    if not 1 <= len(text) <= 1000:
        return False, 'range: string length must be from 1 to 1000'
    if any(not ('a' <= ch <= 'z') for ch in text):
        return False, 'alphabet: expected lowercase English letters'

    return True, ''
