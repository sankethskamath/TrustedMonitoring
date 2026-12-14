def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, 'format: input must be text'

    text = input_text
    if text.endswith('\r\n'):
        text = text[:-2]
    elif text.endswith('\n'):
        text = text[:-1]

    left = 0
    right = len(text)
    while left < right and text[left] in ' \t':
        left += 1
    while right > left and text[right - 1] in ' \t':
        right -= 1

    token = text[left:right]
    if not token or any(ch < '0' or ch > '9' for ch in token):
        return False, 'format: expected one ASCII integer on one line'

    significant = token.lstrip('0') or '0'
    if len(significant) > 5:
        return False, 'range: year must be at most 99999'
    if len(significant) < 4 or (len(significant) == 4 and significant < '1000'):
        return False, 'range: year must be at least 1000'

    return True, ''
