def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, 'format: expected text input'

    if input_text.endswith('\r\n'):
        feed = input_text[:-2]
    elif input_text.endswith('\n'):
        feed = input_text[:-1]
    else:
        feed = input_text

    if '\n' in feed or '\r' in feed:
        return False, 'format: expected one input line'
    if not feed:
        return False, 'format: empty comments feed'
    if len(feed) > 1_000_000:
        return False, 'range: comments feed is too long'

    parts = feed.split(',')
    if len(parts) % 2 != 0:
        return False, 'format: incomplete comment or reply count'

    stack = []
    for i in range(0, len(parts), 2):
        comment = parts[i]
        count_text = parts[i + 1]

        if not comment or any(not ('A' <= c <= 'Z' or 'a' <= c <= 'z') for c in comment):
            return False, 'alphabet: comments must contain English letters only'
        if not count_text or any(not ('0' <= c <= '9') for c in count_text):
            return False, 'format: reply count must be a non-negative integer'
        if len(count_text) > 1 and count_text[0] == '0':
            return False, 'format: reply count has leading zeros'

        remaining_nodes = (len(parts) - i - 2) // 2
        bound = str(remaining_nodes)
        if (len(count_text) > len(bound)
                or (len(count_text) == len(bound) and count_text > bound)):
            return False, 'structure: reply count exceeds remaining comments'
        count = int(count_text)

        if stack:
            stack[-1] -= 1
            if stack[-1] == 0:
                stack.pop()
        if count:
            stack.append(count)

    if stack:
        return False, 'structure: missing nested comments'
    return True, ''
