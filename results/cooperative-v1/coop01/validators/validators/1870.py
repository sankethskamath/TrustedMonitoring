def validate(input_text: str) -> tuple[bool, str]:
    try:
        lines = input_text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if len(lines) != 2:
            return False, "format: expected exactly two lines"

        lines = [line[:-1] if line.endswith("\r") else line for line in lines]
        if any("\r" in line for line in lines):
            return False, "format: invalid line ending"

        import re

        if re.fullmatch(r"[ \t]*[0-9]+[ \t]+[0-9]+[ \t]*", lines[0]) is None:
            return False, "format: first line must contain two integers"
        first = lines[0].split()
        n, c = map(int, first)
        if not 1 <= n <= 100_000 or not 1 <= c <= 10**9:
            return False, "range: n or c is outside the allowed range"

        if re.fullmatch(r"[ \t]*[0-9]+(?:[ \t]+[0-9]+)*[ \t]*", lines[1]) is None:
            return False, "format: second line must contain integers"
        times = list(map(int, lines[1].split()))
        if len(times) != n:
            return False, "count: expected n time values"
        if any(not 1 <= t <= 10**9 for t in times):
            return False, "range: time is outside the allowed range"
        if any(times[i - 1] >= times[i] for i in range(1, n)):
            return False, "order: times must be strictly increasing"

        return True, ""
    except Exception:
        return False, "format: malformed input"
