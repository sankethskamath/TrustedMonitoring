import re


def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"

        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if not lines:
            return False, "format: missing input"

        def fields(line: str) -> list[str]:
            stripped = line.strip(" \t")
            return re.split(r"[ \t]+", stripped) if stripped else []

        def parse_count(token: str) -> int | None:
            if not token or any(ch < "0" or ch > "9" for ch in token):
                return None
            significant = token.lstrip("0") or "0"
            if len(significant) > 4:
                return 10000
            return int(significant)

        header = fields(lines[0])
        if len(header) != 2:
            return False, "format: first line must contain two integers"

        n = parse_count(header[0])
        m = parse_count(header[1])
        if n is None or m is None:
            return False, "format: invalid integer"
        if not 1 <= n <= 3000 or not 1 <= m <= 3000:
            return False, "range: n and m must be between 1 and 3000"
        if len(lines) != m + 2:
            return False, "count: expected exactly m word-pair lines and one lecture line"

        def valid_word(word: str) -> bool:
            return 1 <= len(word) <= 10 and all("a" <= ch <= "z" for ch in word)

        first_language = set()
        second_language = set()

        for i in range(1, m + 1):
            pair = fields(lines[i])
            if len(pair) != 2:
                return False, "format: each word-pair line must contain two words"

            a, b = pair
            if not valid_word(a) or not valid_word(b):
                return False, "alphabet: words must be 1 to 10 lowercase English letters"
            if a in first_language or b in second_language:
                return False, "distinctness: words must be unique within each language"

            first_language.add(a)
            second_language.add(b)

        if first_language & second_language:
            return False, "distinctness: no word may occur in both languages"

        lecture = fields(lines[-1])
        if len(lecture) != n:
            return False, "count: lecture must contain exactly n words"
        for word in lecture:
            if not valid_word(word):
                return False, "alphabet: lecture words must be 1 to 10 lowercase English letters"
            if word not in first_language:
                return False, "promise: every lecture word must belong to the first language"

        return True, ""
    except Exception:
        return False, "format: malformed input"
