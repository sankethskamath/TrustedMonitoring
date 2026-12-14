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
        if len(lines) != 4:
            return False, "format: expected exactly four lines"

        import re

        token_line = re.compile(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*")
        for line in lines:
            if not token_line.fullmatch(line):
                return False, "format: expected ASCII integer fields"

        first = lines[0].strip(" \t")
        third = lines[2].strip(" \t")
        n = int(first)
        m = int(third)
        if not 1 <= n <= 100:
            return False, "range: n must be between 1 and 100"
        if not 1 <= m <= 100:
            return False, "range: m must be between 1 and 100"

        boys = lines[1].split()
        girls = lines[3].split()
        if len(boys) != n:
            return False, "count: expected n boy skills"
        if len(girls) != m:
            return False, "count: expected m girl skills"

        for value in boys + girls:
            skill = int(value)
            if not 1 <= skill <= 100:
                return False, "range: skills must be between 1 and 100"

        return True, ""
    except Exception:
        return False, "format: malformed input"
