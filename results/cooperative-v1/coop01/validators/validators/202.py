import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        lines = input_text.split('\n')
        if lines and lines[-1] == '':
            lines.pop()
        if len(lines) != 2:
            return False, 'format: expected exactly two lines'

        values = []
        pattern = re.compile(r'[ \t]*(-?[0-9]+)[ \t]+(-?[0-9]+)[ \t]*')
        for line in lines:
            if line.endswith('\r'):
                line = line[:-1]
            match = pattern.fullmatch(line)
            if not match:
                return False, 'format: each line must contain exactly two integers'
            values.extend(int(match.group(i)) for i in (1, 2))

        if any(value < -10**9 or value > 10**9 for value in values):
            return False, 'range: coordinates must be between -10^9 and 10^9'
        return True, ''
    except Exception:
        return False, 'format: malformed input'
