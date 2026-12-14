"""Generate a maze from a config file, save it and display it."""

import sys

from config_loader import ConfigError, load_config
from mazegen import MazeGenerator
from display import render, WALL_COLORS


def main() -> None:
    """Run the program: read the config, build the maze, save it."""
    if len(sys.argv) != 2:
        print("usage: python3 a_maze_ing.py <config_file>", file=sys.stderr)
        sys.exit(1)

    try:
        config = load_config(sys.argv[1])
        maze = MazeGenerator(
            config.width,
            config.height,
            config.entry,
            config.exit,
            config.perfect,
            config.seed,
        )
        maze.generate()
        solution = maze.solve()
        if maze.pattern_skipped:
            print(
                "Error: maze too small to draw the 42 pattern",
                file=sys.stderr,
            )
        write_output(maze, config.output_file, solution)
        print("\n".join(render(maze, WALL_COLORS[0], True)))
    except (ConfigError, ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


def write_output(maze: MazeGenerator, path: str, solution: str) -> None:
    """Write the maze to path in the subject's hexadecimal format."""
    with open(path, "w", encoding="utf-8") as file:
        for row in maze.grid:
            file.write("".join(f"{c:X}" for c in row) + "\n")
        file.write("\n")
        entry_x, entry_y = maze.entry
        file.write(f"{entry_x},{entry_y}\n")
        exit_x, exit_y = maze.exit
        file.write(f"{exit_x},{exit_y}\n")
        file.write(solution + "\n")


if __name__ == "__main__":
    main()
