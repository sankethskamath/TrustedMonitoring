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
        if len(lines) != 2 or any(line == "" for line in lines):
            return False, "format: expected exactly two nonempty lines"

        n_text, k = lines
        if any(c < "0" or c > "9" for c in n_text):
            return False, "format: n must be an ASCII decimal integer"

        significant_n = n_text.lstrip("0")
        if not significant_n or len(significant_n) > 10:
            return False, "range: n must be between 2 and 10^9"
        n = int(significant_n)
        if not 2 <= n <= 10**9:
            return False, "range: n must be between 2 and 10^9"

        if any(c < "0" or c > "9" for c in k):
            return False, "format: k must contain only ASCII decimal digits"
        if not 1 <= len(k) <= 60:
            return False, "count: k must contain between 1 and 60 symbols"
        if len(k) > 1 and k[0] == "0":
            return False, "format: k must not contain leading zeros"

        limit = 10**18
        best = [None] * (len(k) + 1)
        best[0] = 0

        for i in range(len(k)):
            prefix_value = best[i]
            if prefix_value is None:
                continue

            value = 0
            for j in range(i, min(len(k), i + 9)):
                if j > i and k[i] == "0":
                    break
                value = value * 10 + (ord(k[j]) - ord("0"))
                if value >= n:
                    break
                if i == 0 and value == 0 and k != "0":
                    continue

                candidate = prefix_value * n + value
                end = j + 1
                if candidate <= limit and (
                    best[end] is None or candidate < best[end]
                ):
                    best[end] = candidate

        if best[len(k)] is None:
            return False, "promise: no valid base-n interpretation with answer at most 10^18"

        return True, ""
    except Exception:
        return False, "format: malformed input"
