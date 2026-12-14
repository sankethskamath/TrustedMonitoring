import re


def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 4:
            return False, "format: expected exactly four lines"

        parsed = []
        for line in lines:
            if not re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", line):
                return False, "format: each line must contain ASCII integers"
            parsed.append([int(token) for token in line.split()])

        if len(parsed[0]) != 3:
            return False, "count: first line must contain three integers"

        g, d, f = parsed[0]
        if any(count < 1 or count > 1000 for count in (g, d, f)):
            return False, "range: player counts must be from 1 to 1000"
        if g + d + f > 1000:
            return False, "range: total player count exceeds 1000"

        for line, count in zip(parsed[1:], (g, d, f)):
            if len(line) != count:
                return False, "count: player number count does not match"

        numbers = parsed[1] + parsed[2] + parsed[3]
        if any(number < 1 or number > 100000 for number in numbers):
            return False, "range: player numbers must be from 1 to 100000"
        if len(set(numbers)) != len(numbers):
            return False, "distinctness: player numbers must be unique"

        return True, ""
    except Exception:
        return False, "format: malformed input"
