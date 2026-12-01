import re
import itertools
import math
from collections import Counter

def parse_grid(data: str):
    """Parse a grid
    Example input:
    123
    456
    789
    Output:
    Column, Row
    """
    return [[char for char in line] for line in data.splitlines()]

DIRECTIONS_4 = [(-1, 0), (0, 1), (1, 0), (0, -1)]
DIRECTIONS_8 = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]

def neighbours4(grid, r, c):
    """Yield (row, col, value) for the up/right/down/left neighbours of (r, c) that are in bounds."""
    rows, cols = len(grid), len(grid[0])
    for dr, dc in DIRECTIONS_4:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            yield nr, nc, grid[nr][nc]

def neighbours8(grid, r, c):
    """Yield (row, col, value) for all 8 surrounding neighbours of (r, c) that are in bounds."""
    rows, cols = len(grid), len(grid[0])
    for dr, dc in DIRECTIONS_8:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            yield nr, nc, grid[nr][nc]

def compass_search(grid, r, c, target="@", directions=DIRECTIONS_8):
    """Count neighbours of (r, c) equal to target, using explicit bounds checks.

    Uses 0 <= nr < rows and 0 <= nc < cols rather than try/except IndexError:
    a bare except IndexError does not catch negative indices, which wrap
    around to the opposite edge of the grid instead of raising.
    """
    rows, cols = len(grid), len(grid[0])
    count = 0
    for dr, dc in directions:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == target:
            count += 1
    return count

def grid_positions(grid, target=None):
    """Yield (row, col) for every cell, or every cell equal to target if given."""
    for r, row in enumerate(grid):
        for c, value in enumerate(row):
            if target is None or value == target:
                yield r, c

def transpose(rows):
    """Transpose a list of equal-length rows into a list of columns."""
    return [list(col) for col in zip(*rows)]

def merge_intervals(intervals):
    """Merge overlapping/adjacent (start, end) integer intervals, sort-and-sweep, O(n log n).

    Inclusive bounds: (1, 3) and (4, 6) are adjacent and merge into (1, 6).
    """
    if not intervals:
        return []
    ordered = sorted(intervals)
    merged = [list(ordered[0])]
    for start, end in ordered[1:]:
        if start <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return [tuple(interval) for interval in merged]

def add_range(sets, new_set):
    """Merge new_set into sets, combining with any existing set it shares an element with."""
    new_set = set(new_set)
    merged = new_set.copy()
    remaining = []

    for s in sets:
        if s & new_set:  # If there's overlap
            merged |= s  # Merge it
        else:
            remaining.append(s)

    remaining.append(merged)
    return remaining

class UnionFind:
    """Disjoint Set Union over arbitrary hashable keys.

    Path compression + union by rank + subtree size tracking. Accepts any
    iterable of hashable keys (not just contiguous ints) — build once from
    every element you'll ever union, since keys can't be added afterward.
    """

    def __init__(self, keys):
        self.index = {key: i for i, key in enumerate(keys)}
        self.parent = list(range(len(self.index)))
        self.rank = [0] * len(self.index)
        self.size = [1] * len(self.index)

    def _find_idx(self, i):
        if self.parent[i] != i:
            self.parent[i] = self._find_idx(self.parent[i])  # Path compression
        return self.parent[i]

    def find(self, x):
        return self._find_idx(self.index[x])

    def connected(self, x, y):
        return self._find_idx(self.index[x]) == self._find_idx(self.index[y])

    def union(self, x, y):
        ri, rj = self._find_idx(self.index[x]), self._find_idx(self.index[y])
        if ri == rj:
            return False  # Already connected

        # Union by rank
        if self.rank[ri] < self.rank[rj]:
            ri, rj = rj, ri
        self.parent[rj] = ri
        self.size[ri] += self.size[rj]
        if self.rank[ri] == self.rank[rj]:
            self.rank[ri] += 1
        return True  # Successfully merged

    def get_size(self, x):
        return self.size[self._find_idx(self.index[x])]

def parse_coordinates(data: str) -> list[complex]:
    """Parse coordinate pairs as complex numbers.

    Example input:
    0,9
    5,9

    Returns a list of complex numbers where:
    - real part represents x coordinate
    - imaginary part represents y coordinate
    """
    return [complex(int(x), int(y)) for line in data.splitlines()
            for x, y in [line.split(',')]]

def parse_blocks(data: str) -> list[list[str]]:
    """Parse input separated by blank lines.
    Example input:
    block1 line1
    block1 line2

    block2 line1
    """
    return [block.splitlines() for block in data.split('\n\n')]

def parse_key_value(data: str) -> dict[str, int]:
    """Parse key-value pairs.
    Example input:
    key1: 123
    key2: 456
    """
    result = {}
    for line in data.splitlines():
        key, value = line.split(': ')
        result[key] = int(value)
    return result

def letter_count(string: str):
    return Counter(string)

def skip_index(line: list):
    return ((line[:i] + line[i + 1:]) for i in range(len(line)))

def parse_integers(s: str) -> list[int]:
    """
    Extract all integers from a string, including negative numbers.

    Examples:
    parse_integers("Day 1: 83 -4 26") -> [1, 83, -4, 26]
    parse_integers("Temperature: -5 degrees") -> [-5]
    """
    return [int(num) for num in re.findall(r'-?\d+', s)]

def sliding_window(iterable, window_size):
    """
    Create sliding windows of a specified size over an iterable.

    Examples:
    list(sliding_window([1,2,3,4,5], 3)) -> [(1,2,3), (2,3,4), (3,4,5)]
    """
    it = iter(iterable)
    window = tuple(itertools.islice(it, window_size))
    if len(window) == window_size:
        yield window
    for elem in it:
        window = window[1:] + (elem,)
        yield window

def lcm(a: int, b: int) -> int:
    """
    Calculate Least Common Multiple of two numbers.

    Example:
    lcm(4, 6) -> 12
    """
    return abs(a * b) // math.gcd(a, b)

if __name__ == "__main__":
    pass
