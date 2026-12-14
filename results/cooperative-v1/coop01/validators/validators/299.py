def validate(input_text: str) -> tuple[bool, str]:
    import re

    try:
        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        # Accept LF or CRLF, but not bare carriage returns.
        normalized = []
        for line in lines:
            if "\r" in line:
                if line.endswith("\r") and line.count("\r") == 1:
                    line = line[:-1]
                else:
                    return False, "format: malformed line ending"
            normalized.append(line)

        if len(normalized) != 2:
            return False, "format: expected exactly two lines"

        token_pattern = re.compile(r"[ \t]*([+-]?[0-9]+)(?:[ \t]+([+-]?[0-9]+))*[ \t]*")
        first = normalized[0]
        second = normalized[1]

        if not token_pattern.fullmatch(first):
            return False, "format: first line must contain one integer"
        first_tokens = re.findall(r"[+-]?[0-9]+", first)
        if len(first_tokens) != 1:
            return False, "format: first line must contain one integer"

        if not re.fullmatch(r"[ \t]*[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*", second):
            return False, "format: malformed integer list"

        n = int(first_tokens[0])
        if not 1 <= n <= 20:
            return False, "range: n must be between 1 and 20"

        values = [int(x) for x in re.findall(r"[+-]?[0-9]+", second)]
        if len(values) != n:
            return False, "count: expected n exercise counts"
        if any(not 1 <= x <= 25 for x in values):
            return False, "range: exercise counts must be between 1 and 25"

        totals = [0, 0, 0]
        for i, value in enumerate(values):
            totals[i % 3] += value
        if totals.count(max(totals)) != 1:
            return False, "promise: muscle with the most training must be unique"

        return True, ""
    except Exception:
        return False, "format: malformed input"
