"""Tests for maze generation."""
from mazegen import MazeGenerator


def test_same_seed_same_maze() -> None:
    """Two generators with the same seed build the same grid."""
    a = MazeGenerator(20, 15, (0, 0), (19, 14), True, 42)
    b = MazeGenerator(20, 15, (0, 0), (19, 14), True, 42)

    a.generate()
    b.generate()
    assert a.grid == b.grid

    c = MazeGenerator(20, 15, (0, 0), (19, 14), True, 7)
    c.generate()
    assert a.grid != c.grid


def test_pattern_cells_are_closed() -> None:
    """Every cell of the "42" keeps its four walls."""
    m = MazeGenerator(20, 15, (0, 0), (19, 14), True, 42)
    m.generate()
    assert not m.pattern_skipped
    assert len(m.pattern_cells) == 20
    for x, y in m.pattern_cells:
        assert m.grid[y][x] == 0xF


def test_all_non_pattern_cells_reachable() -> None:
    """Every cell outside the "42" can be reached from the entry."""
    m = MazeGenerator(20, 15, (0, 0), (19, 14), True, 42)
    m.generate()
    assert m.is_fully_connected()
