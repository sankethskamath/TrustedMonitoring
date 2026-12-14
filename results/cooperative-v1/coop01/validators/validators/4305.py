import re

def validate(input_text: str) -> tuple[bool, str]:
    try:
        if input_text.endswith("\r\n"):
            body = input_text[:-2]
        elif input_text.endswith("\n"):
            body = input_text[:-1]
        else:
            body = input_text

        match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", body)
        if match is None:
            return False, "format: expected H A on one line"

        for name, token in zip(("H", "A"), match.groups()):
            normalized = token.lstrip("0") or "0"
            if len(normalized) > 5 or int(normalized) < 1 or int(normalized) > 10000:
                return False, f"range: {name} must be between 1 and 10000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
