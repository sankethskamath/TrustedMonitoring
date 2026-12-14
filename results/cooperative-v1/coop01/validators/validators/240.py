def validate(input_text: str) -> tuple[bool, str]:
    try:
        text = input_text.replace("\r\n", "\n")
        if "\r" in text:
            return False, "format: invalid line ending"
        if text.endswith("\n"):
            text = text[:-1]

        lines = text.split("\n")
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        received, remembered = lines
        if not received or not remembered:
            return False, "format: both strings must be non-empty"
        if any(ch < "0" or ch > "9" for ch in received):
            return False, "alphabet: received string must contain only ASCII digits"
        if any(ch < "0" or ch > "9" for ch in remembered):
            return False, "alphabet: remembered string must contain only ASCII digits"
        if len(received) > 1_000_000:
            return False, "range: received string is too long"

        m = len(received)
        received_counts = [0] * 10
        for ch in received:
            received_counts[ord(ch) - 48] += 1

        possible_lengths = []
        for digits_in_length in range(1, len(str(m)) + 1):
            n_length = m - digits_in_length
            if n_length >= 1 and len(str(n_length)) == digits_in_length:
                possible_lengths.append(n_length)

        if not possible_lengths:
            return False, "promise: received length cannot be n followed by its digit count"

        remembered_counts = [0] * 10
        for ch in remembered:
            remembered_counts[ord(ch) - 48] += 1

        for n_length in possible_lengths:
            if len(remembered) > n_length:
                continue

            available = received_counts[:]
            for ch in str(n_length):
                available[ord(ch) - 48] -= 1
            if any(count < 0 for count in available):
                continue

            if any(remembered_counts[i] > available[i] for i in range(10)):
                continue

            remainder = [
                available[i] - remembered_counts[i] for i in range(10)
            ]

            # A one-digit integer may be zero. For longer integers, the
            # leading digit must be nonzero.
            if n_length == 1 or remembered[0] != "0":
                return True, ""

            # If the remembered substring starts with zero, put a remaining
            # nonzero digit before it to avoid a leading zero.
            if sum(remainder[1:]) > 0:
                return True, ""

        return False, "promise: no valid integer can contain the remembered substring"
    except Exception:
        return False, "format: malformed input"
