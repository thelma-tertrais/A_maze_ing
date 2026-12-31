"""Generate a maze from a config file, save it and display it."""

import sys
import random
import os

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
        if os.path.abspath(config.output_file) == os.path.abspath(sys.argv[1]):
            raise ConfigError("OUTPUT_FILE must not be the config file")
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
        message = ""
        if maze.pattern_skipped:
            message = "Error: maze too small to draw the 42 pattern."
        write_output(maze, config.output_file, solution)
        run_menu(maze, config.output_file, message)
    except (ConfigError, ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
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


def clear_screen() -> None:
    """Clear the terminal and move the cursor to the top-left."""
    print("\033[2J\033[H", end="")


def ask_choice() -> str:
    """Read the user's menu choice; Ctrl+C or Ctrl+D means quit."""
    try:
        return input("Choice: ").strip()
    except (KeyboardInterrupt, EOFError):
        print()
        return "4"


def run_menu(maze: MazeGenerator, path: str, message: str = "") -> None:
    """Show the maze and let the user interact with it until they quit."""
    show_path = True
    color_index = 0
    while True:
        clear_screen()
        print("\n".join(render(maze, WALL_COLORS[color_index], show_path)))
        print("1: new maze  2: show/hide path  3: wall colour  4: quit")
        if message:
            print(message)
            message = ""
        choice = ask_choice()
        if choice == "1":
            maze.seed = random.randint(0, 1_000_000)
            maze.generate()
            solution = maze.solve()
            write_output(maze, path, solution)
        elif choice == "2":
            show_path = not show_path
        elif choice == "3":
            color_index = (color_index + 1) % len(WALL_COLORS)
        elif choice == "4":
            break
        else:
            message = "Invalid choice: 1,2,3,4 valids"


if __name__ == "__main__":
    main()
