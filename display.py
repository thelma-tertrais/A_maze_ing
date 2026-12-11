"""Draw a maze in the terminal."""

from mazegen import MazeGenerator


def render(maze: MazeGenerator) -> list[str]:
    """Return the maze as lines of text (walls only for now)."""
    lines: list[str] = []
    for y in range(maze.height):
        top = "+"
        middle = ""
        for x in range(maze.width):
            top += "---" if maze.has_wall(x, y, "N") else "   "
            top += "+"
            middle += "|" if maze.has_wall(x, y, "W") else " "
            middle += "   "
        middle += "|"
        lines.append(top)
        lines.append(middle)
    lines.append("+" + "---+" * maze.width)   # le sol : toujours fermé (bord)
    return lines
