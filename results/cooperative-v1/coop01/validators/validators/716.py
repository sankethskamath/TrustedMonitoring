import re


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

        match = re.fullmatch(
            r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]+([0-9]+)[ \t]*",
            lines[0],
        )
        if match is None:
            return False, "format: expected three integers on the first line"

        n, a, b = map(int, match.groups())
        if not 1 <= n <= 10**5:
            return False, "range: n must be between 1 and 100000"
        if not 1 <= a <= n or not 1 <= b <= n:
            return False, "range: airport ids must be between 1 and n"

        companies = lines[1]
        if len(companies) != n:
            return False, "count: company string must have length n"
        if re.fullmatch(r"[01]+", companies) is None:
            return False, "alphabet: company string must contain only 0 and 1"

        return True, ""
    except Exception:
        return False, "format: malformed input"
