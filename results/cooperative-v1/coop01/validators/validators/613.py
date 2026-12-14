def validate(input_text: str) -> tuple[bool, str]:
    try:
        import re

        if not isinstance(input_text, str):
            return False, "format: expected text input"

        match = re.fullmatch(
            r"[ \t\r\n\v\f]*([0-9]+)[ \t\r\n\v\f]+([0-9]+)"
            r"[ \t\r\n\v\f]+([0-9]+)[ \t\r\n\v\f]*",
            input_text,
        )
        if match is None:
            return False, "format: expected exactly three positive integers"

        for token in match.groups():
            normalized = token.lstrip("0") or "0"
            if normalized == "0" or len(normalized) > 19 or (
                len(normalized) == 19 and normalized > "1000000000000000000"
            ):
                return False, "range: each integer must be between 1 and 10^18"

        return True, ""
    except Exception:
        return False, "format: malformed input"
