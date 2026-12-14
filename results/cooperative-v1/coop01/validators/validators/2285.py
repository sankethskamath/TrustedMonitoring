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
        if not lines or not lines[0]:
            return False, "format: missing record count"

        count_text = lines[0]
        if any(ch < "0" or ch > "9" for ch in count_text):
            return False, "format: record count must be an ASCII integer"
        significant = count_text.lstrip("0")
        if not significant:
            return False, "range: record count must be between 1 and 100"
        if len(significant) > 3 or int(significant) > 100:
            return False, "range: record count must be between 1 and 100"
        n = int(significant)

        if len(lines) != n + 1:
            return False, "count: expected exactly n address lines"

        allowed = "0123456789abcdef"

        def valid_blocks(part: str) -> list[str] | None:
            if not part:
                return []
            blocks = part.split(":")
            for block in blocks:
                if not block or len(block) > 4:
                    return None
                if any(ch not in allowed for ch in block):
                    return None
            return blocks

        for address in lines[1:]:
            if not address:
                return False, "format: empty address"
            if any(ch not in allowed + ":" for ch in address):
                return False, "alphabet: address contains an invalid character"

            marker = address.find("::")
            if marker < 0:
                blocks = valid_blocks(address)
                if blocks is None:
                    return False, "format: invalid address block"
                if len(blocks) != 8:
                    return False, "structure: address must expand to eight blocks"
            else:
                if address.find("::", marker + 2) >= 0:
                    return False, "structure: address may contain at most one ::"
                left = valid_blocks(address[:marker])
                right = valid_blocks(address[marker + 2:])
                if left is None or right is None:
                    return False, "format: invalid address block"
                if len(left) + len(right) >= 8:
                    return False, "structure: :: must abbreviate at least one block"

        return True, ""
    except Exception:
        return False, "format: malformed input"
