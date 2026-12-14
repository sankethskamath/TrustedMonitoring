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
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        import re
        match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", lines[0])
        if match is None:
            return False, "format: expected two ASCII integers on the first line"

        values = []
        for token in match.groups():
            normalized = token.lstrip("0") or "0"
            if len(normalized) > 6:
                return False, "range: n and k are outside the allowed bounds"
            values.append(int(normalized))
        n, k = values

        if not (1 <= k < n <= 100000):
            return False, "range: require 1 <= k < n <= 100000"

        rooms = lines[1]
        if len(rooms) != n:
            return False, "format: room string must have length n"
        if any(ch not in "01" for ch in rooms):
            return False, "alphabet: room string must contain only 0 and 1"
        if rooms.count("0") < k + 1:
            return False, "promise: at least k + 1 rooms must be unoccupied"

        return True, ""
    except Exception:
        return False, "format: malformed input"
