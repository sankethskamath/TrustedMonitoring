def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"
        if any(ord(ch) > 127 for ch in input_text):
            return False, "format: non-ASCII character"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        for line in lines:
            if any(ch not in "0123456789 \t" for ch in line):
                return False, "format: invalid character"

        first = lines[0].split()
        if len(first) != 1 or not first[0].isascii() or not first[0].isdigit():
            return False, "format: expected one integer on the first line"
        n = int(first[0])
        if not 2 <= n <= 200000:
            return False, "range: n must be between 2 and 200000"

        sequence = lines[1].split()
        if len(sequence) != n:
            return False, "count: expected exactly n door labels"
        if any(value not in ("0", "1") for value in sequence):
            return False, "alphabet: door labels must be 0 or 1"
        if "0" not in sequence or "1" not in sequence:
            return False, "promise: both exits must have at least one door"

        return True, ""
    except Exception:
        return False, "format: malformed input"
