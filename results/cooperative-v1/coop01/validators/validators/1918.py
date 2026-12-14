def validate(input_text: str) -> tuple[bool, str]:
    import re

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
            return False, "format: expected exactly three lines"

        if re.fullmatch(r"[ \t]*[0-9]+[ \t]*", lines[0], flags=re.ASCII) is None:
            return False, "format: invalid n"
        n = int(lines[0].strip(" \t"))
        if not 1 <= n <= 500_000:
            return False, "range: n must be between 1 and 500000"

        strengths_line = lines[1].strip(" \t")
        if not strengths_line:
            return False, "count: expected n strengths"
        strengths = re.split(r"[ \t]+", strengths_line)
        if len(strengths) != n:
            return False, "count: expected exactly n strengths"
        for value in strengths:
            if re.fullmatch(r"[0-9]+", value, flags=re.ASCII) is None:
                return False, "format: invalid strength"
            strength = int(value)
            if not 1 <= strength <= 1_000_000_000:
                return False, "range: strength must be between 1 and 1000000000"

        assignment = lines[2]
        if re.fullmatch(r"[AB]+", assignment, flags=re.ASCII) is None:
            return False, "alphabet: assignment must contain only A or B"
        if len(assignment) != n:
            return False, "count: assignment must contain exactly n characters"

        return True, ""
    except Exception:
        return False, "format: malformed input"
