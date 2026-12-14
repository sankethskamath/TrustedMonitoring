def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one input line"

    line = text.strip(" \t")
    if not line or any(ch in " \t" for ch in line):
        return False, "format: expected one integer token"

    digits = line
    if digits[:1] in ("+", "-"):
        digits = digits[1:]
    if not digits or any(ch < "0" or ch > "9" for ch in digits):
        return False, "format: expected an ASCII integer"

    normalized = digits.lstrip("0") or "0"
    if len(normalized) > 3:
        return False, "range: s must be between 1 and 100"
    value = int(line)
    if not 1 <= value <= 100:
        return False, "range: s must be between 1 and 100"

    seen = {value: 1}
    current = value
    index = 1
    while True:
        current = current // 2 if current % 2 == 0 else 3 * current + 1
        index += 1
        if current in seen:
            if index > 1_000_000:
                return False, "promise: minimum repeated-term index exceeds 1000000"
            return True, ""
        if current > 1_000_000:
            return False, "promise: a sequence element exceeds 1000000"
        if index > 1_000_000:
            return False, "promise: no repeated term by index 1000000"
        seen[current] = index
