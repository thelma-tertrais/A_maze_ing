"""Draw a maze in the terminal."""

from mazegen import MazeGenerator


def cell_content(
    maze: MazeGenerator, x: int, y: int, show_path: bool
) -> str:
    """Return the 3 characters drawn inside cell (x, y)."""
    if (x, y) == maze.entry:
        return " E "
    if (x, y) == maze.exit:
        return " X "
    if (x, y) in maze.pattern_cells:
        return "███"
    if show_path and (x, y) in maze.path_cells:
        return " · "
    return "   "


def render(maze: MazeGenerator, show_path: bool) -> list[str]:
    """Return the maze as lines of text."""
    lines: list[str] = []
    for y in range(maze.height):
        top = "+"
        middle = ""
        for x in range(maze.width):
            top += "---" if maze.has_wall(x, y, "N") else "   "
            top += "+"
            middle += "|" if maze.has_wall(x, y, "W") else " "
            middle += cell_content(maze, x, y, show_path)
        middle += "|"
        lines.append(top)
        lines.append(middle)
    lines.append("+" + "---+" * maze.width)   # le sol : toujours fermé (bord)
    return lines
