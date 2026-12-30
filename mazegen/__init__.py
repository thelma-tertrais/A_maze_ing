"""mazegen: reusable maze generator.

Example:
    from mazegen import MazeGenerator

    maze = MazeGenerator(20, 15, entry=(0, 0), exit=(19, 14),
                         perfect=True, seed=42)
    maze.generate()
    path = maze.solve()        # shortest path, e.g. "EESSE..."
    maze.grid                  # grid[y][x]: walls as bits N=1 E=2 S=4 W=8
    maze.path_cells            # cells of the shortest path
"""
from mazegen.generator import MazeGenerator

__all__ = ["MazeGenerator"]
