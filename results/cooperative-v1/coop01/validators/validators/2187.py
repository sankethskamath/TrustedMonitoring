import re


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
            return False, "format: missing test-case count"

        def single_integer(line: str):
            if re.fullmatch(r"[ \t]*[0-9]+[ \t]*", line) is None:
                return None
            return re.search(r"[0-9]+", line).group(0)

        def bounded_value(token: str, upper: int):
            normalized = token.lstrip("0") or "0"
            limit = str(upper)
            if len(normalized) > len(limit) or (
                len(normalized) == len(limit) and normalized > limit
            ):
                return None
            return int(normalized)

        t_token = single_integer(lines[0])
        if t_token is None:
            return False, "format: expected test-case count"
        t = bounded_value(t_token, 100)
        if t is None or t < 1:
            return False, "range: test-case count must be from 1 to 100"

        if len(lines) != 1 + 2 * t:
            return False, "count: expected exactly two lines per test case"

        total_n = 0
        for case in range(t):
            n_token = single_integer(lines[1 + 2 * case])
            if n_token is None:
                return False, "format: expected one integer for n"
            n = bounded_value(n_token, 200000)
            if n is None or n < 1:
                return False, "range: n must be from 1 to 200000"

            total_n += n
            if total_n > 200000:
                return False, "range: sum of n exceeds 200000"

            array_line = lines[2 + 2 * case]
            if re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", array_line) is None:
                return False, "format: expected a line of integer heights"

            values = re.findall(r"[0-9]+", array_line)
            if len(values) != n:
                return False, "count: number of heights does not match n"

            for token in values:
                if bounded_value(token, 1000000000) is None:
                    return False, "range: height must be from 0 to 1000000000"

        return True, ""
    except Exception:
        return False, "format: malformed input"
