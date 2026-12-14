def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text.replace("\r\n", "\n")
    if "\r" in text:
        return False, "format: invalid line ending"
    if text.endswith("\n"):
        text = text[:-1]

    lines = text.split("\n")
    if len(lines) != 4:
        return False, "count: expected exactly four lines"

    lengths = []
    for i, label in enumerate("ABCD"):
        line = lines[i]
        prefix = label + "."
        if not line.startswith(prefix):
            return False, "format: expected prefix " + prefix
        description = line[len(prefix):]
        if not 1 <= len(description) <= 100:
            return False, "range: description length must be 1 to 100"
        if any(not ("A" <= ch <= "Z" or "a" <= ch <= "z" or ch == "_")
               for ch in description):
            return False, "alphabet: invalid description character"
        lengths.append(len(description))

    great = [
        i for i, length in enumerate(lengths)
        if all(length * 2 <= other for j, other in enumerate(lengths) if j != i)
        or all(length >= other * 2 for j, other in enumerate(lengths) if j != i)
    ]
    return True, ""
