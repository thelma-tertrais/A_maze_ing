"""Tests for maze generation."""
import pytest


import time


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


def test_pacman_rules() -> None:
    """A Pac-Man board is coherent, connected, loopy, with rare dead ends."""
    m = MazeGenerator(20, 15, (0, 0), (19, 14), False, 42)
    m.generate()
    assert m.walls_coherent()
    assert m.is_fully_connected()
    assert m.count_loops() >= 2
    assert not m.has_open_3x3()
    assert len(m._dead_ends()) <= 3


def test_pacman_many_seeds() -> None:
    """Pac-Man rules hold for 20 seeds and several sizes."""
    for seed in range(20):
        for w, h in [(9, 7), (20, 15), (30, 20)]:
            m = MazeGenerator(w, h, (0, 0), (w - 1, h - 1), False, seed)
            m.generate()
            assert m.walls_coherent()
            assert m.is_fully_connected()
            assert m.count_loops() >= 2
            assert not m.has_open_3x3()
            assert len(m._dead_ends()) <= 3


def test_pacman_too_small() -> None:
    """A 2x2 maze cannot hold two loops: Pac-Man mode refuses it."""
    m = MazeGenerator(2, 2, (0, 0), (1, 1), False, 1)
    with pytest.raises(ValueError):
        m.generate()


def test_pacman_same_seed_same_maze() -> None:
    """Pac-Man mode is reproducible too."""
    a = MazeGenerator(20, 15, (0, 0), (19, 14), False, 42)
    b = MazeGenerator(20, 15, (0, 0), (19, 14), False, 42)
    c = MazeGenerator(20, 15, (0, 0), (19, 14), False, 7)
    a.generate()
    b.generate()
    c.generate()
    assert a.grid == b.grid
    assert a.grid != c.grid


def test_smallest_maze() -> None:
    """A 2x2 perfect maze is valid and solvable."""
    m = MazeGenerator(2, 2, (0, 0), (1, 1), True, 1)
    m.generate()
    assert m.walls_coherent()
    assert m.is_fully_connected()
    assert m.count_loops() == 0
    m.solve()
    assert m.path_cells[-1] == m.exit


def test_pattern_size_limit() -> None:
    """The "42" is skipped below 9x7 and placed from 9x7."""
    small = MazeGenerator(8, 6, (0, 0), (7, 5), True, 1)
    small.generate()
    assert small.pattern_skipped
    assert len(small.pattern_cells) == 0
    assert small.is_fully_connected()
    ok = MazeGenerator(9, 7, (0, 0), (8, 6), True, 1)
    ok.generate()
    assert not ok.pattern_skipped
    assert len(ok.pattern_cells) == 20


def test_invalid_entry_exit() -> None:
    """Entry and exit must be inside the maze and different."""
    with pytest.raises(ValueError):
        MazeGenerator(5, 5, (0, 0), (9, 7))
    with pytest.raises(ValueError):
        MazeGenerator(5, 5, (0, 0), (0, 0))


def test_invalid_size() -> None:
    """A maze must be at least 2x2."""
    with pytest.raises(ValueError):
        MazeGenerator(5, 1, (0, 0), (4, 0))


def test_large_maze_is_fast() -> None:
    """A 100x100 maze is generated and solved in under one second."""
    for perfect in (True, False):
        m = MazeGenerator(100, 100, (0, 0), (99, 99), perfect, 1)
        start = time.perf_counter()
        m.generate()
        m.solve()
        assert time.perf_counter() - start < 1.0
        assert m.is_fully_connected()
