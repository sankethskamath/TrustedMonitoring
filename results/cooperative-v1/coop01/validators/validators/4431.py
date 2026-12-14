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
        if len(lines) != 3:
            return False, "format: expected exactly three lines"

        def fields(line):
            return [part for part in line.split(" ") if part]

        first = fields(lines[0])
        if len(first) != 2:
            return False, "format: expected two integers on the first line"

        values = []
        for token in first:
            if not token or any(ch < "0" or ch > "9" for ch in token):
                return False, "format: invalid integer"
            value = 0
            for ch in token:
                value = value * 10 + ord(ch) - ord("0")
                if value > 200001:
                    value = 200001
            values.append(value)

        n, k = values
        if not 1 <= n <= 200000:
            return False, "range: n must be between 1 and 200000"
        if not 1 <= k <= 26:
            return False, "range: k must be between 1 and 26"

        s = lines[1]
        if len(s) != n:
            return False, "count: string length must equal n"
        if any(ch < "a" or ch > "z" for ch in s):
            return False, "alphabet: string must contain lowercase Latin letters"

        letters = fields(lines[2])
        if len(letters) != k:
            return False, "count: expected exactly k available letters"
        if any(len(ch) != 1 or ch < "a" or ch > "z" for ch in letters):
            return False, "alphabet: available letters must be lowercase Latin letters"
        if len(set(letters)) != k:
            return False, "distinctness: available letters must be distinct"

        return True, ""
    except Exception:
        return False, "format: malformed input"
