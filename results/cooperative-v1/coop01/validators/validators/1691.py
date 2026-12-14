def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    whitespace = " \t\n\r\v\f"
    tokens = []
    i = 0
    length = len(input_text)

    while i < length:
        while i < length and input_text[i] in whitespace:
            i += 1
        if i == length:
            break
        start = i
        while i < length and input_text[i] not in whitespace:
            if not ("0" <= input_text[i] <= "9"):
                return False, "format: expected ASCII decimal integers"
            i += 1
        tokens.append(input_text[start:i])
        if len(tokens) > 2:
            return False, "count: expected exactly two integers"

    if len(tokens) != 2:
        return False, "count: expected exactly two integers"

    values = []
    for token in tokens:
        value = 0
        for char in token:
            value = value * 10 + (ord(char) - ord("0"))
            if value > 1_000_000:
                break
        values.append(value)

    n, k = values
    if not 5 <= n <= 1_000_000:
        return False, "range: n must be between 5 and 1000000"
    if not 2 <= k <= n - 2:
        return False, "range: k must be between 2 and n-2"

    a, b = n, k
    while b:
        a, b = b, a % b
    if a != 1:
        return False, "promise: gcd(n, k) must equal 1"

    return True, ""
