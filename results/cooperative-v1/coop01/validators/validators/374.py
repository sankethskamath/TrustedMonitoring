import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if len(lines) != 3:
            return False, "count: expected exactly three input lines"

        def tokens_for(line: str):
            if re.fullmatch(
                r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*",
                line,
            ) is None:
                return None
            return line.split()

        def bounded_integer(token: str) -> int:
            negative = token[0] == "-"
            start = 1 if token[0] in "+-" else 0
            value = 0
            cap = 10**10
            for char in token[start:]:
                value = min(cap, value * 10 + ord(char) - ord("0"))
            return -value if negative else value

        first = tokens_for(lines[0])
        if first is None:
            return False, "format: malformed first line"
        if len(first) != 1:
            return False, "count: first line must contain one integer"

        n = bounded_integer(first[0])
        if not 2 <= n <= 200000:
            return False, "range: n must be between 2 and 200000"

        parents = tokens_for(lines[1])
        if parents is None:
            return False, "format: malformed parent line"
        if len(parents) != n - 1:
            return False, "count: expected n-1 parent integers"

        citizens = tokens_for(lines[2])
        if citizens is None:
            return False, "format: malformed citizen line"
        if len(citizens) != n:
            return False, "count: expected n citizen counts"

        for i, token in enumerate(parents, start=2):
            parent = bounded_integer(token)
            if not 1 <= parent < i:
                return False, "order: each parent must be in [1, i-1]"

        for token in citizens:
            count = bounded_integer(token)
            if not 0 <= count <= 10**9:
                return False, "range: citizen counts must be between 0 and 10^9"

        return True, ""
    except Exception:
        return False, "format: malformed input"
