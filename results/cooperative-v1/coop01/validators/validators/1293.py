import re


def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    try:
        lines = input_text.split("\n")
        if input_text.endswith("\n"):
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        lines = [line[:-1] if line.endswith("\r") else line for line in lines]

        first = re.fullmatch(r"[ \t]*([+-]?[0-9]+)[ \t]*", lines[0])
        if first is None:
            return False, "format: first line must contain one ASCII integer"

        token = first.group(1)
        digits = token.lstrip("+-").lstrip("0") or "0"
        if len(digits) > 6:
            return False, "range: n must be between 1 and 200000"
        n = int(token)
        if not 1 <= n <= 200000:
            return False, "range: n must be between 1 and 200000"

        second = lines[1]
        if re.fullmatch(
            r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*", second
        ) is None:
            return False, "format: second line must contain ASCII integers"

        values = re.findall(r"[+-]?[0-9]+", second)
        if len(values) != n:
            return False, "count: expected exactly n array values"

        for value in values:
            digits = value.lstrip("+-").lstrip("0") or "0"
            if len(digits) > 10:
                return False, "range: each array value must be between -1000000000 and 1000000000"
            if not -1000000000 <= int(value) <= 1000000000:
                return False, "range: each array value must be between -1000000000 and 1000000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
