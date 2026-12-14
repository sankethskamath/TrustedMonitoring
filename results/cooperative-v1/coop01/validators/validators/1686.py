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

        if not lines:
            return False, "format: missing header"

        import re

        header = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", lines[0])
        if header is None:
            return False, "format: header must contain two ASCII integers"

        n = int(header.group(1))
        k = int(header.group(2))
        if not (1 <= k <= n <= 100_000):
            return False, "range: require 1 <= k <= n <= 100000"

        if len(lines) != n + 1:
            return False, "count: expected exactly n address lines"

        address_pattern = re.compile(
            r"(0|[1-9][0-9]{0,2})\."
            r"(0|[1-9][0-9]{0,2})\."
            r"(0|[1-9][0-9]{0,2})\."
            r"(0|[1-9][0-9]{0,2})"
        )
        seen = set()
        for line in lines[1:]:
            match = address_pattern.fullmatch(line)
            if match is None:
                return False, "format: invalid IP address"
            octets = tuple(map(int, match.groups()))
            if any(value > 255 for value in octets):
                return False, "range: IP address octet exceeds 255"
            if octets in seen:
                return False, "distinctness: IP addresses must be distinct"
            seen.add(octets)

        return True, ""
    except Exception:
        return False, "format: malformed input"
