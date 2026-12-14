def validate(input_text: str) -> tuple[bool, str]:
    try:
        import re

        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        match = re.fullmatch(
            r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*",
            lines[0],
        )
        if match is None:
            return False, "format: expected two integers on the first line"

        def parse_bounded(token: str) -> int:
            negative = token.startswith("-")
            digits = token[1:] if token[:1] in "+-" else token
            significant = digits.lstrip("0") or "0"
            if len(significant) > 6:
                return -100001 if negative else 100001
            value = int(significant)
            return -value if negative else value

        n = parse_bounded(match.group(1))
        k = parse_bounded(match.group(2))
        if not 1 <= n <= 100000:
            return False, "range: n must be between 1 and 100000"
        if not 0 <= k <= n:
            return False, "range: k must be between 0 and n"

        s = lines[1]
        if any(ch not in "ab" for ch in s):
            return False, "alphabet: string must contain only 'a' and 'b'"
        if len(s) != n:
            return False, "count: string length must equal n"

        return True, ""
    except Exception:
        return False, "format: malformed input"
