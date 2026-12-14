def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text
        if text.endswith("\n"):
            text = text[:-1]
            if text.endswith("\r"):
                text = text[:-1]

        if "\n" in text or "\r" in text:
            return False, "format: expected exactly one input line"

        parts = text.split(" ")
        if len(parts) != 2 or any(not part for part in parts):
            return False, "format: expected two integers separated by one space"

        for part in parts:
            if any(ch < "0" or ch > "9" for ch in part):
                return False, "alphabet: integers must use ASCII digits"

            significant = part.lstrip("0")
            if len(significant) > 4 or (len(significant) == 4 and significant > "1000"):
                return False, "range: each integer must be between 0 and 1000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
