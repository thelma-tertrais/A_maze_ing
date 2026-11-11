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
