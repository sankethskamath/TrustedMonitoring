def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        lines = [line[:-1] if line.endswith("\r") else line for line in lines]

        if len(lines) != 3:
            return False, "count: expected exactly three lines"

        lowercase = "abcdefghijklmnopqrstuvwxyz"
        for i, layout in enumerate(lines[:2], 1):
            if len(layout) != 26 or any(ch not in lowercase for ch in layout):
                return False, f"format: layout {i} must contain 26 lowercase letters"
            if len(set(layout)) != 26:
                return False, f"distinctness: layout {i} contains repeated letters"

        text = lines[2]
        if not 1 <= len(text) <= 1000:
            return False, "range: text length must be between 1 and 1000"
        allowed = lowercase + lowercase.upper() + "0123456789"
        if any(ch not in allowed for ch in text):
            return False, "alphabet: text must contain only English letters and digits"

        return True, ""
    except Exception:
        return False, "format: malformed input"
