def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, 'format: input must be text'

        if input_text.endswith('\n'):
            input_text = input_text[:-1]
            if input_text.endswith('\r'):
                input_text = input_text[:-1]

        if '\n' in input_text or '\r' in input_text:
            return False, 'format: expected a single line'

        n = len(input_text)
        if n == 0:
            return False, 'count: command must contain at least one lexeme'
        if n > 100_000:
            return False, 'range: command line is too long'

        for ch in input_text:
            o = ord(ch)
            if not (
                65 <= o <= 90
                or 97 <= o <= 122
                or 48 <= o <= 57
                or ch in '.,?!\" '
            ):
                return False, 'alphabet: invalid character in command line'

        i = 0
        lexemes = 0
        while i < n:
            while i < n and input_text[i] == ' ':
                i += 1
            if i == n:
                break

            lexemes += 1
            if input_text[i] == '"':
                i += 1
                while i < n and input_text[i] != '"':
                    i += 1
                if i == n:
                    return False, 'promise: unmatched quote'
                i += 1
                if i < n and input_text[i] != ' ':
                    return False, 'promise: quoted lexeme must end at a token boundary'
            else:
                while i < n and input_text[i] != ' ':
                    if input_text[i] == '"':
                        return False, 'promise: quote must begin a lexeme'
                    i += 1

        if lexemes == 0:
            return False, 'count: command must contain at least one lexeme'

        return True, ''
    except Exception:
        return False, 'format: malformed input'
