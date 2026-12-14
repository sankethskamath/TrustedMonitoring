import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    if input_text.endswith("\r\n"):
        line = input_text[:-2]
    elif input_text.endswith("\n"):
        line = input_text[:-1]
    else:
        line = input_text

    if "\n" in line or "\r" in line:
        return False, "format: expected exactly one input line"

    line = line.strip(" \t")
    if not line:
        return False, "format: expected two strings"

    fields = re.split(r"[ \t]+", line)
    if len(fields) != 2:
        return False, "format: expected exactly two strings"

    for field in fields:
        if not all("a" <= ch <= "z" for ch in field):
            return False, "alphabet: strings must contain only lowercase English letters"
        if not 1 <= len(field) <= 100:
            return False, "range: string lengths must be between 1 and 100"

    return True, ""
