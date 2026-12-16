"""Draw a maze in the terminal."""

from mazegen import MazeGenerator


RESET = "\033[0m"
ENTRY_COLOR = "\033[32m"      # vert
EXIT_COLOR = "\033[31m"       # rouge
PATTERN_COLOR = "\033[36m"    # cyan
PATH_COLOR = "\033[33m"       # jaune
WALL_COLORS = ["\033[37m", "\033[34m", "\033[35m", "\033[32m"]


def cell_content(
    maze: MazeGenerator, x: int, y: int, show_path: bool
) -> tuple[str, str]:
    """Return the text drawn inside cell (x, y) and its colour."""
    if (x, y) == maze.entry:
        return " E ", ENTRY_COLOR
    if (x, y) == maze.exit:
        return " X ", EXIT_COLOR
    if (x, y) in maze.pattern_cells:
        return "███", PATTERN_COLOR
    if show_path and (x, y) in maze.path_cells:
        return " · ", PATH_COLOR
    return "   ", ""


def render(maze: MazeGenerator, wall_color: str, show_path: bool) -> list[str]:
    """Return the maze as lines of text with colours."""
    lines: list[str] = []
    for y in range(maze.height):
        top = wall_color + "+"
        middle = wall_color
        for x in range(maze.width):
            top += "---" if maze.has_wall(x, y, "N") else "   "
            top += "+"
            middle += "|" if maze.has_wall(x, y, "W") else " "
            text, color = cell_content(maze, x, y, show_path)
            if color:
                middle += color + text + wall_color
            else:
                middle += text
        middle += "|"
        lines.append(top + RESET)
        lines.append(middle + RESET)
    lines.append(wall_color + "+" + "---+" * maze.width + RESET)
    return lines
