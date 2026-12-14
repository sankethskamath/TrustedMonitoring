def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if not lines:
            return False, "format: missing input"

        header = lines[0]
        if not re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+){4}[ \t]*", header):
            return False, "format: expected five ASCII integers on the first line"

        n, a, b, k, f = map(int, header.split())
        if not 1 <= n <= 300:
            return False, "range: n must be between 1 and 300"
        if not 1 <= b < a <= 100:
            return False, "range: require 1 <= b < a <= 100"
        if not 0 <= k <= 300:
            return False, "range: k must be between 0 and 300"
        if not 1 <= f <= 1000:
            return False, "range: f must be between 1 and 1000"

        if len(lines) != n + 1:
            return False, "count: expected exactly n trip lines"

        for i, line in enumerate(lines[1:], 1):
            match = re.fullmatch(r"([A-Za-z]{1,20}) ([A-Za-z]{1,20})", line)
            if not match:
                return False, f"format: invalid trip line {i}"
            if match.group(1) == match.group(2):
                return False, f"distinctness: trip line {i} has identical stops"

        return True, ""
    except Exception:
        return False, "format: malformed input"


import re
