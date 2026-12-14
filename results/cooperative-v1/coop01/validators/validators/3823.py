def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        first, second = lines
        if any(ch not in "0123456789 \t" for ch in first):
            return False, "format: invalid first line"
        n_tokens = first.split()
        if len(n_tokens) != 1 or not n_tokens[0].isascii() or not n_tokens[0].isdigit():
            return False, "format: expected one integer on the first line"

        n = 0
        for ch in n_tokens[0]:
            n = n * 10 + ord(ch) - ord("0")
            if n > 2000:
                return False, "range: n must be between 1 and 2000"
        if n < 1:
            return False, "range: n must be between 1 and 2000"

        if any(ch not in "0123456789. \t" for ch in second):
            return False, "format: invalid character on the second line"
        values = second.split()
        if len(values) != 2 * n:
            return False, "count: expected exactly 2n real numbers"

        for token in values:
            if token.count(".") != 1:
                return False, "format: each real number must have exactly three decimal places"
            whole, fractional = token.split(".")
            if (not whole or not whole.isascii() or not whole.isdigit()
                    or len(fractional) != 3 or not fractional.isascii()
                    or not fractional.isdigit()):
                return False, "format: each real number must have exactly three decimal places"

            significant_whole = whole.lstrip("0") or "0"
            if len(significant_whole) > 5:
                return False, "range: real numbers must be between 0 and 10000"
            whole_value = int(significant_whole)
            fractional_value = int(fractional)
            if whole_value > 10000 or (whole_value == 10000 and fractional_value != 0):
                return False, "range: real numbers must be between 0 and 10000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
