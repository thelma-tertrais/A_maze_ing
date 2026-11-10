"""Generating the maze"""

import sys

from config_loader import ConfigError, load_config


def main() -> None:

    if len(sys.argv) != 2:
        print("usage: python3 a_maze_ing.py <config_file", file=sys.stderr)
        sys.exit(1)

    try:
        config = load_config(sys.argv[1])
    except ConfigError as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)

    print(config)


if __name__ == "__main__":
    main()
