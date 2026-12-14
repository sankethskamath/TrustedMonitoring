def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    try:
        import re

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        pattern = r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*"
        parsed = []
        for line in lines:
            match = re.fullmatch(pattern, line)
            if match is None:
                return False, "format: each line must contain exactly two integers"
            parsed.append((int(match.group(1)), int(match.group(2))))

        H, W = parsed[0]
        h, w = parsed[1]

        if not (1 <= H <= 20 and 1 <= W <= 20):
            return False, "range: H and W must be between 1 and 20"
        if not (1 <= h <= H and 1 <= w <= W):
            return False, "range: h and w must be positive and within H and W"

        return True, ""
    except Exception:
        return False, "format: malformed input"
