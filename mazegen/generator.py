import random


"""Maze generation engine for A-Maze-ing.

Conventions:
    - Coordinates are (x, y): x = column, y = row, (0, 0) = top-left.
    - The grid is stored as grid[y][x].
    - Wall bits: N=1, E=2, S=4, W=8. A set bit means the wall is closed.
    - Invalid parameters raise ValueError; this module never prints.
"""

# direction: (bit, dx, dy, opposite)
DIRECTIONS: dict[str, tuple[int, int, int, str]] = {
    "N": (1, 0, -1, "S"),
    "E": (2, 1, 0, "W"),
    "S": (4, 0, 1, "N"),
    "W": (8, -1, 0, "E"),
}

PATTERN_42: list[str] = [
    "#.#.###",
    "#.#...#",
    "###.###",
    "..#.#..",
    "..#.###",
]


class MazeGenerator:
    """Generate and solve a rectangular maze.

    Args:
        width: Number of columns.
        height: Number of rows.
        entry: (x, y) of the entry cell.
        exit: (x, y) of the exit cell.
        perfect: True for a single-path maze, False for Pac-Man mode.
        seed: Optional seed for reproducible generation.
    """

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
        perfect: bool = True,
        seed: int | None = None,
    ) -> None:
        if width < 2 or height < 2:
            raise ValueError("width and height must be at least 2")
        self.width = width
        self.height = height
        if not self.in_bounds(*entry) or not self.in_bounds(*exit):
            raise ValueError("entry and exit must be inside the maze")
        if entry == exit:
            raise ValueError("entry and exit must be different")
        self.entry = entry
        self.exit = exit
        self.perfect = perfect
        self.seed = seed
        self.grid: list[list[int]] = [[0xF for x in range(self.width)]
                                      for y in range(self.height)]
        self.pattern_cells: set[tuple[int, int]] = set()
        self.path_cells: list[tuple[int, int]] = []
        self.pattern_skipped: bool = False

    def in_bounds(self, x: int, y: int) -> bool:
        """Return True if (x, y) is inside the grid."""
        return 0 <= x < self.width and 0 <= y < self.height

    def has_wall(self, x: int, y: int, direction: str) -> bool:
        """Return True if the wall on this side of (x, y) is closed."""
        bit = DIRECTIONS[direction][0]
        return self.grid[y][x] & bit != 0

    def remove_wall(self, x: int, y: int, direction: str) -> None:
        """Open the wall between (x, y) and its neighbour.

        Raises:
            ValueError: If (x, y) or its neighbour is outside the grid."""
        bit, dx, dy, opp = DIRECTIONS[direction]
        nx, ny = x + dx, y + dy
        if not self.in_bounds(x, y) or not self.in_bounds(nx, ny):
            raise ValueError(
                f"cannot remove border wall {direction} of ({x}, {y})"
            )
        self.grid[y][x] &= ~bit
        self.grid[ny][nx] &= ~DIRECTIONS[opp][0]

    def _add_wall(self, x: int, y: int, direction: str) -> None:
        """Close the wall between (x, y) and its neighbour.

        Raises:
            ValueError: If (x, y) or its neighbour is outside the grid.
        """
        bit, dx, dy, opp = DIRECTIONS[direction]
        nx, ny = x + dx, y + dy
        if not self.in_bounds(x, y) or not self.in_bounds(nx, ny):
            raise ValueError(
                f"cannot add border wall {direction} of ({x}, {y})"
            )
        self.grid[y][x] |= bit
        self.grid[ny][nx] |= DIRECTIONS[opp][0]

    def generate(self) -> None:
        """Build the maze: perfect, or a Pac-Man board if perfect is False."""
        self.grid = [
            [0xF for x in range(self.width)]
            for y in range(self.height)
            ]
        self._place_pattern()
        self._carve()
        if not self.perfect:
            self._open_dead_ends()
            self._add_loops()
            if self.count_loops() < 2:
                raise ValueError("maze too small for Pac-Man mode")

    def neighbours(self, x: int, y: int) -> list[tuple[str, int, int]]:
        """Return (direction, nx, ny) for each neighbour inside the grid."""
        result: list[tuple[str, int, int]] = []
        for direction, (_, dx, dy, _) in DIRECTIONS.items():
            nx, ny = x + dx, y + dy
            if self.in_bounds(nx, ny):
                result.append((direction, nx, ny))
        return result

    def _bfs(self) -> dict[tuple[int, int], tuple[int, int]]:
        """Explore from the entry through open walls.

        Returns a dict mapping each reachable cell to the cell it was
        reached from. The entry is its own parent.
        """
        parent: dict[tuple[int, int], tuple[int, int]] = {
            self.entry: self.entry
        }
        queue = [self.entry]
        while queue:
            x, y = queue.pop(0)
            for d, nx, ny in self.neighbours(x, y):
                if not self.has_wall(x, y, d) and (nx, ny) not in parent:
                    parent[(nx, ny)] = (x, y)
                    queue.append((nx, ny))
        return parent

    def is_fully_connected(self) -> bool:
        """Return True if every cell outside the "42" is reachable."""
        expected = self.width * self.height - len(self.pattern_cells)
        return len(self._bfs()) == expected

    def walls_coherent(self) -> bool:
        """Return True if both sides of every inner wall agree."""
        for y in range(self.height):
            for x in range(self.width):
                for d in ("E", "S"):
                    _, dx, dy, opp = DIRECTIONS[d]
                    nx, ny = x + dx, y + dy
                    if not self.in_bounds(nx, ny):
                        continue
                    if self.has_wall(x, y, d) != self.has_wall(nx, ny, opp):
                        return False
        return True

    def _block_open(self, bx: int, by: int) -> bool:
        """Return True if the 3x3 block with top-left (bx, by) has no inner wall."""
        for dy in range(3):
            for dx in range(3):
                x, y = bx + dx, by + dy
                if dx < 2 and self.has_wall(x, y, "E"):
                    return False
                if dy < 2 and self.has_wall(x, y, "S"):
                    return False
        return True

    def _open_block_around(self, x: int, y: int) -> bool:
        """Return True if a 3x3 block containing (x, y) is fully open."""
        for by in range(max(0, y - 2), min(y, self.height - 3) + 1):
            for bx in range(max(0, x - 2), min(x, self.width - 3) + 1):
                if self._block_open(bx, by):
                    return True
        return False

    def _candidates(
        self, x: int, y: int, rng: random.Random
    ) -> list[tuple[str, int, int]]:
        """Return walls to try for a dead end, dead-end neighbours first."""
        options = [
            (d, nx, ny)
            for d, nx, ny in self.neighbours(x, y)
            if self.has_wall(x, y, d) and (nx, ny) not in self.pattern_cells
        ]
        rng.shuffle(options)
        options.sort(key=lambda o: not self._is_dead_end(o[1], o[2]))
        return options

    def _open_dead_ends(self) -> None:
        """Open one wall of each dead end, never creating a 3x3 room."""
        rng = random.Random(self.seed)
        ends = self._dead_ends()
        rng.shuffle(ends)
        for x, y in ends:
            if not self._is_dead_end(x, y):
                continue
            for d, nx, ny in self._candidates(x, y, rng):
                self.remove_wall(x, y, d)
                if self._open_block_around(x, y):
                    self._add_wall(x, y, d)
                else:
                    break

    def _add_loops(self) -> None:
        """Open extra walls until the maze has at least two loops."""
        rng = random.Random(self.seed)
        walls: list[tuple[int, int, str]] = []
        for y in range(self.height):
            for x in range(self.width):
                for d in ("E", "S"):
                    _, dx, dy, _ = DIRECTIONS[d]
                    nx, ny = x + dx, y + dy
                    if not self.in_bounds(nx, ny):
                        continue
                    if (self.has_wall(x, y, d)
                            and (x, y) not in self.pattern_cells
                            and (nx, ny) not in self.pattern_cells):
                        walls.append((x, y, d))
        rng.shuffle(walls)
        for x, y, d in walls:
            if self.count_loops() >= 2:
                return
            self.remove_wall(x, y, d)
            if self._open_block_around(x, y):
                self._add_wall(x, y, d)

    def has_open_3x3(self) -> bool:
        """Return True if any 3x3 block of the maze is fully open."""
        for by in range(self.height - 2):
            for bx in range(self.width - 2):
                if self._block_open(bx, by):
                    return True
        return False

    def _is_dead_end(self, x: int, y: int) -> bool:
        """Return True if (x, y) has exactly three closed walls."""
        closed = 0
        for d in DIRECTIONS:
            if self.has_wall(x, y, d):
                closed += 1
        return closed == 3

    def _dead_ends(self) -> list[tuple[int, int]]:
        """Return every dead-end cell of the maze."""
        return [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if self._is_dead_end(x, y)
        ]

    def count_loops(self) -> int:
        """Return the number of independent loops (0 for a perfect maze)."""
        passages = 0
        for y in range(self.height):
            for x in range(self.width):
                for d in ("E", "S"):
                    _, dx, dy, _ = DIRECTIONS[d]
                    nx, ny = x + dx, y + dy
                    if not self.in_bounds(nx, ny):
                        continue
                    if not self.has_wall(x, y, d):
                        passages += 1
        cells = self.width * self.height - len(self.pattern_cells)
        return passages - (cells - 1)

    def solve(self) -> str:
        """Find the shortest path from entry to exit.

        Fills path_cells and returns the path as N/E/S/W letters.
        """
        parent = self._bfs()
        path = [self.exit]
        while path[-1] != self.entry:
            path.append(parent[path[-1]])
        path.reverse()
        self.path_cells = path
        letters: list[str] = []
        for i in range(len(path) - 1):
            x, y = path[i]
            nx, ny = path[i + 1]
            for d, (_, dx, dy, _) in DIRECTIONS.items():
                if (x + dx, y + dy) == (nx, ny):
                    letters.append(d)
        return "".join(letters)

    def _place_pattern(self) -> None:
        """Choose where the "42" goes and fill pattern_cells.

        Sets pattern_skipped to True if the maze is too small or no
        position avoids the entry, the exit and the centre cell.
        """
        ph = len(PATTERN_42)
        pw = len(PATTERN_42[0])
        self.pattern_cells = set()
        self.pattern_skipped = False
        if self.width < pw + 2 or self.height < ph + 2:
            self.pattern_skipped = True
            return
        centre = (self.width // 2, self.height // 2)
        forbidden = {self.entry, self.exit, centre}
        best_ox = (self.width - pw) // 2
        best_oy = (self.height - ph) // 2
        offsets = [
            (ox, oy)
            for oy in range(1, self.height - ph)
            for ox in range(1, self.width - pw)
        ]
        offsets.sort(key=lambda o: abs(o[0] - best_ox) + abs(o[1] - best_oy))
        for ox, oy in offsets:
            cells = {
                (ox + px, oy + py)
                for py, row in enumerate(PATTERN_42)
                for px, ch in enumerate(row)
                if ch == "#"
            }
            if not cells & forbidden:
                self.pattern_cells = cells
                return
        self.pattern_skipped = True

    def _carve(self) -> None:
        """Carve a perfect maze with an iterative backtracker."""
        rng = random.Random(self.seed)
        visited = set(self.pattern_cells)
        stack = [self.entry]
        visited.add(self.entry)
        while stack:
            x, y = stack[-1]
            options = [
                (d, nx, ny)
                for d, nx, ny in self.neighbours(x, y)
                if (nx, ny) not in visited
                ]
            if not options:
                stack.pop()
                continue
            d, nx, ny = rng.choice(options)
            self.remove_wall(x, y, d)
            visited.add((nx, ny))
            stack.append((nx, ny))
