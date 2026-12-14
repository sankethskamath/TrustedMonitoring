def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        # Accept LF or CRLF line endings, but not bare carriage returns.
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()  # Allow one ordinary trailing newline.
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        import re

        match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", lines[0])
        if match is None:
            return False, "format: expected two ASCII integers on the first line"

        n, k = map(int, match.groups())
        if not (1 <= n <= 100 and 1 <= k <= 100):
            return False, "range: n and k must be between 1 and 100"

        s = lines[1]
        if len(s) != n:
            return False, "count: string length must equal n"
        if any(ch not in "RPS" for ch in s):
            return False, "alphabet: string must contain only R, P, and S"

        return True, ""
    except Exception:
        return False, "format: malformed input"
