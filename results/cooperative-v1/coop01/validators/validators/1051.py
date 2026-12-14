def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        text = input_text.replace("\r\n", "\n")
        if text.endswith("\n"):
            text = text[:-1]
        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        def tokens(line: str) -> list[str]:
            result = []
            current = []
            for ch in line:
                if ch in " \t\v\f":
                    if current:
                        result.append("".join(current))
                        current = []
                else:
                    current.append(ch)
            if current:
                result.append("".join(current))
            return result

        first = tokens(lines[0])
        if len(first) != 1:
            return False, "format: first line must contain one integer"

        def parse_uint(token: str, limit: int) -> tuple[int, bool] | None:
            if not token:
                return None
            value = 0
            over_limit = False
            for ch in token:
                if ch < "0" or ch > "9":
                    return None
                if not over_limit:
                    value = value * 10 + ord(ch) - ord("0")
                    if value > limit:
                        over_limit = True
            return value, over_limit

        parsed_k = parse_uint(first[0], 25)
        if parsed_k is None:
            return False, "format: K must be an ASCII integer"
        k, k_over = parsed_k
        if k_over or k < 1:
            return False, "range: K must be between 1 and 25"

        rank_tokens = tokens(lines[1])
        if len(rank_tokens) != k:
            return False, "count: expected exactly K ranks"

        ranks = set()
        for token in rank_tokens:
            parsed_rank = parse_uint(token, 1_000_000)
            if parsed_rank is None:
                return False, "format: ranks must be ASCII integers"
            rank, rank_over = parsed_rank
            if rank_over or rank < 1:
                return False, "range: ranks must be between 1 and 1000000"
            if rank in ranks:
                return False, "distinctness: ranks must be distinct"
            ranks.add(rank)

        return True, ""
    except Exception:
        return False, "format: malformed input"
