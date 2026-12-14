import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()  # Allow one ordinary trailing newline.

        normalized = []
        for line in lines:
            if line.endswith("\r"):
                line = line[:-1]  # Accept CRLF line endings.
            if "\r" in line:
                return False, "format: unexpected carriage return"
            normalized.append(line)

        if not normalized:
            return False, "format: missing header"

        match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", normalized[0])
        if not match:
            return False, "format: header must contain two integers"

        n, m = map(int, match.groups())
        if not (1 <= n <= 100 and 1 <= m <= 100):
            return False, "range: n and m must be between 1 and 100"

        if len(normalized) != n + 1:
            return False, "count: expected exactly n floor lines"

        expected = 2 * m
        for row in normalized[1:]:
            row = row.strip(" \t")
            if not row:
                return False, "format: floor line is empty"

            if all(ch in "01" for ch in row):
                if len(row) != expected:
                    return False, "count: floor line has the wrong number of windows"
            else:
                if any(ch not in "01 \t" for ch in row):
                    return False, "alphabet: floor lines may contain only 0 and 1"
                bits = re.split(r"[ \t]+", row)
                if len(bits) != expected or any(bit not in ("0", "1") for bit in bits):
                    return False, "count: floor line must contain exactly 2*m bits"

        return True, ""
    except Exception:
        return False, "format: malformed input"
