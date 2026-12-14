def validate(input_text: str) -> tuple[bool, str]:
    try:
        if not isinstance(input_text, str):
            return False, "format: input must be text"

        if input_text.endswith("\r\n"):
            s = input_text[:-2]
        elif input_text.endswith("\n"):
            s = input_text[:-1]
        else:
            s = input_text

        if not s:
            return False, "count: bill must be non-empty"
        if len(s) > 1000:
            return False, "range: bill length exceeds 1000"

        def valid_price(token: str) -> tuple[bool, str]:
            if not token or not ("0" <= token[0] <= "9") or not ("0" <= token[-1] <= "9"):
                return False, "format: malformed price"

            parts = token.split(".")
            if any(not part for part in parts):
                return False, "format: malformed price"

            cents = 0
            if len(parts[-1]) == 2:
                cents = int(parts[-1])
                if cents == 0:
                    return False, "format: zero cents must be omitted"
                dollar_parts = parts[:-1]
            else:
                dollar_parts = parts

            if not dollar_parts:
                return False, "format: missing dollar amount"

            first = dollar_parts[0]
            if not all("0" <= ch <= "9" for ch in first):
                return False, "format: malformed dollar amount"
            if first == "0":
                if len(dollar_parts) != 1:
                    return False, "format: leading zero in dollar amount"
            elif not (1 <= len(first) <= 3):
                return False, "format: malformed dollar grouping"

            for group in dollar_parts[1:]:
                if len(group) != 3 or not all("0" <= ch <= "9" for ch in group):
                    return False, "format: malformed dollar grouping"

            dollars = int(first)
            for group in dollar_parts[1:]:
                dollars = dollars * 1000 + int(group)

            if dollars > 1_000_000 or (dollars == 1_000_000 and cents):
                return False, "promise: price exceeds 1000000 dollars"
            return True, ""

        i = 0
        while i < len(s):
            start = i
            while i < len(s) and "a" <= s[i] <= "z":
                i += 1
            name_length = i - start
            if name_length == 0:
                return False, "alphabet: expected a lowercase purchase name"
            if name_length > 10:
                return False, "range: purchase name exceeds 10 letters"

            price_start = i
            while i < len(s) and (
                ("0" <= s[i] <= "9") or s[i] == "."
            ):
                i += 1
            if i == price_start:
                return False, "format: missing purchase price"

            ok, reason = valid_price(s[price_start:i])
            if not ok:
                return False, reason

            if i < len(s) and not ("a" <= s[i] <= "z"):
                return False, "alphabet: unexpected character in bill"

        return True, ""
    except Exception:
        return False, "format: malformed input"
