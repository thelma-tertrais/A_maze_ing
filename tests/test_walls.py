"""Tests for wall handling in MazeGenerator."""
import pytest

from mazegen import MazeGenerator


def make() -> MazeGenerator:
    """Return a fresh 3x2 maze with all walls closed."""
    return MazeGenerator(3, 2, (0, 0), (2, 1))


def test_remove_east_also_removes_west() -> None:
    """Opening E of (0,0) must open W of (1,0)."""
    m = make()
    m.remove_wall(0, 0, "E")
    assert not m.has_wall(0, 0, "E")
    assert not m.has_wall(1, 0, "W")
    assert m.has_wall(0, 0, "N")


def test_border_wall_is_refused() -> None:
    """A border wall cannot be removed and the grid stays unchanged."""
    m = make()
    with pytest.raises(ValueError):
        m.remove_wall(0, 0, "N")
    assert m.grid[0][0] == 0xF


def test_neighbours_corner() -> None:
    """A corner cell has exactly two neighbours."""
    assert make().neighbours(0, 0) == [("E", 1, 0), ("S", 0, 1)]


def test_perfect_maze_rules() -> None:
    """A perfect maze is coherent, connected, loop-free, with no 3x3 room."""
    m = MazeGenerator(20, 15, (0, 0), (19, 14), True, 42)
    m.generate()
    assert m.walls_coherent()
    assert m.is_fully_connected()
    assert m.count_loops() == 0
    assert not m.has_open_3x3()


def test_solve_known_snake() -> None:
    """solve() finds the hand-checked path through the 4x4 snake."""
    m = MazeGenerator(4, 4, (0, 0), (3, 3))
    m.grid = [
        [0xD, 0x5, 0x5, 0x3],
        [0x9, 0x5, 0x5, 0x6],
        [0xC, 0x5, 0x5, 0x3],
        [0xD, 0x5, 0x5, 0x6],
    ]
    assert m.solve() == "EEESWWWSEEES"
    assert len(m.path_cells) == 13


def test_solve_real_maze() -> None:
    """The path goes from entry to exit with one letter per step."""
    m = MazeGenerator(20, 15, (0, 0), (19, 14), True, 42)
    m.generate()
    path = m.solve()
    assert m.path_cells[0] == m.entry
    assert m.path_cells[-1] == m.exit
    assert len(m.path_cells) == len(path) + 1
