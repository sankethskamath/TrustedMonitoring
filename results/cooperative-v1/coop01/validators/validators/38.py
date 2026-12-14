def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        lines = text.split("\n")
        if lines and lines[-1] == "" and text.endswith("\n"):
            lines.pop()
        if len(lines) != 3:
            return False, "format: expected exactly three lines"

        def tokens(line: str) -> list[str]:
            return [part for part in line.replace("\t", " ").split(" ") if part]

        def parse_int(token: str) -> int:
            if not token or token[0] in "+-" and len(token) == 1:
                raise ValueError
            digits = token[1:] if token[0] in "+-" else token
            if not digits or any(ch < "0" or ch > "9" for ch in digits):
                raise ValueError
            return int(token)

        first = tokens(lines[0])
        if len(first) != 2:
            return False, "format: first line must contain two integers"
        try:
            n, length = map(parse_int, first)
        except ValueError:
            return False, "format: invalid integer"

        if not 1 <= n <= 50:
            return False, "range: n must be between 1 and 50"
        if not n <= length <= 100:
            return False, "range: L must be between n and 100"

        arrays = []
        for i in (1, 2):
            values = tokens(lines[i])
            if len(values) != n:
                return False, "count: each barrier line must contain exactly n integers"
            try:
                nums = [parse_int(value) for value in values]
            except ValueError:
                return False, "format: invalid integer"
            if any(value < 0 or value >= length for value in nums):
                return False, "range: barrier distances must be between 0 and L-1"
            if any(nums[j] >= nums[j + 1] for j in range(n - 1)):
                return False, "order: barrier distances must be distinct and ascending"
            arrays.append(nums)

        return True, ""
    except Exception:
        return False, "format: malformed input"
