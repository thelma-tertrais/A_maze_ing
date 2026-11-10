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

    def generate(self) -> None:
        """Build the maze (STUB: fixed 4x4 snake, entry 0,0 exit 3,3)."""
        self.grid = [
            [0xD, 0x5, 0x5, 0x3],
            [0x9, 0x5, 0x5, 0x6],
            [0xC, 0x5, 0x5, 0x3],
            [0xD, 0x5, 0x5, 0x6],
        ]

    def solve(self) -> str:
        """Return the shortest path as N/E/S/W letters (STUB)."""
        self.path_cells = [
            (0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (2, 1), (1, 1),
            (0, 1), (0, 2), (1, 2), (2, 2), (3, 2), (3, 3),
        ]
        return "EEESWWWSEEES"
