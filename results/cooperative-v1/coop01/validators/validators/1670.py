def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()

        normalized = []
        for line in lines:
            if line.endswith("\r"):
                line = line[:-1]
            if "\r" in line:
                return False, "format: invalid line ending"
            normalized.append(line)
        lines = normalized

        if len(lines) < 3:
            return False, "count: missing required lines"

        home, away = lines[0], lines[1]
        for name in (home, away):
            if not (1 <= len(name) <= 20) or any(c < "A" or c > "Z" for c in name):
                return False, "alphabet: team names must be 1 to 20 uppercase English letters"
        if home == away:
            return False, "distinctness: team names must differ"

        def parse_bounded(token: str, lower: int, upper: int):
            if not token or any(c < "0" or c > "9" for c in token):
                return None, "format"
            value = 0
            too_large = False
            for c in token:
                if not too_large:
                    value = value * 10 + (ord(c) - ord("0"))
                    if value > upper:
                        too_large = True
            if too_large or value < lower:
                return None, "range"
            return value, ""

        count_tokens = lines[2].split()
        if len(count_tokens) != 1:
            return False, "format: expected one foul count"
        n, issue = parse_bounded(count_tokens[0], 1, 90)
        if issue == "format":
            return False, "format: foul count must be an ASCII integer"
        if issue:
            return False, "range: foul count must be from 1 to 90"

        if len(lines) != n + 3:
            return False, "count: expected exactly the declared number of foul lines"

        previous_time = 0
        for line in lines[3:]:
            fields = line.split()
            if len(fields) != 4:
                return False, "format: each foul line must contain four fields"

            time, issue = parse_bounded(fields[0], 1, 90)
            if issue == "format":
                return False, "format: minute must be an ASCII integer"
            if issue:
                return False, "range: minute must be from 1 to 90"
            if time <= previous_time:
                return False, "order: foul minutes must be strictly increasing"
            previous_time = time

            if fields[1] not in ("h", "a"):
                return False, "alphabet: team indicator must be h or a"

            number, issue = parse_bounded(fields[2], 1, 99)
            if issue == "format":
                return False, "format: player number must be an ASCII integer"
            if issue:
                return False, "range: player number must be from 1 to 99"

            if fields[3] not in ("y", "r"):
                return False, "alphabet: card indicator must be y or r"

        return True, ""
    except Exception:
        return False, "format: malformed input"
