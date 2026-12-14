import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        for i, line in enumerate(lines):
            if "\r" in line:
                if i < len(lines) - 1 and line.endswith("\r") and line.count("\r") == 1:
                    lines[i] = line[:-1]
                else:
                    return False, "format: invalid line ending"

        if len(lines) != 3:
            return False, "format: expected exactly three lines"

        if re.fullmatch(r"[ \t]*[0-9]+[ \t]*", lines[0]) is None:
            return False, "format: first line must contain one integer"
        n = int(re.search(r"[0-9]+", lines[0]).group())
        if not 1 <= n <= 7000:
            return False, "range: n must be from 1 to 7000"

        values = []
        for line in lines[1:]:
            if re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", line) is None:
                return False, "format: invalid integer list"
            values.append([int(x) for x in re.findall(r"[0-9]+", line)])

        a_values, b_values = values
        if len(a_values) != n or len(b_values) != n:
            return False, "count: each list must contain exactly n integers"
        if any(a >= 2**60 for a in a_values):
            return False, "range: a_i must be from 0 to 2^60-1"
        if any(not 1 <= b <= 10**9 for b in b_values):
            return False, "range: b_i must be from 1 to 10^9"

        return True, ""
    except Exception:
        return False, "format: malformed input"
