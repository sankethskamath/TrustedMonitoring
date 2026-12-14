import re
from decimal import Decimal, InvalidOperation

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

        if not re.fullmatch(r"[ \t]*[0-9]+[ \t]*", lines[0]):
            return False, "format: first line must contain one integer"
        n = int(lines[0].strip(" \t"))
        if not 1 <= n <= 100:
            return False, "range: n must be between 1 and 100"

        value_line = lines[1].strip(" \t")
        if not value_line:
            return False, "count: expected n probabilities"
        values = re.split(r"[ \t]+", value_line)
        if len(values) != n:
            return False, "count: expected exactly n probabilities"

        number_pattern = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]{0,6})?|\.[0-9]{1,6})")
        for token in values:
            if not number_pattern.fullmatch(token):
                return False, "format: invalid probability"
            try:
                value = Decimal(token)
            except InvalidOperation:
                return False, "format: invalid probability"
            if value < 0 or value > 1:
                return False, "range: probabilities must be between 0 and 1"

        return True, ""
    except Exception:
        return False, "format: malformed input"
