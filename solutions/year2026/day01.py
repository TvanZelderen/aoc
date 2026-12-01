EXAMPLE_INPUT = """
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
""".strip()

from collections import Counter

def part1(data: str):
    """Solution for part 1."""
    data = [line for line in data.splitlines()]
    cnt = Counter(data).most_common(3)
    return int(cnt[0][0]) * int(cnt[1][0]) * int(cnt[2][0])
    

def part2(data: str):
    """Solution for part 2."""
    data = [line for line in data.splitlines()]
    cnt = Counter(data).most_common()[-3:]
    return int(cnt[0][0]) * int(cnt[1][0]) * int(cnt[2][0])