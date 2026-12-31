*This activity has been created as part of the 42 curriculum by pthevaku, ttertrai.*

# A-Maze-ing

## Description

A-Maze-ing is a Python program that reads a configuration file, generates a
maze, writes it to a file in hexadecimal format and displays it in the
terminal. The maze changes at every run, unless a seed is given in the
configuration: the same seed always gives the same maze. A "42" pattern is
drawn inside the maze with fully closed cells, which the path can never cross.
Every maze is guaranteed to have a solution.

The program has two modes. In perfect mode, there is exactly one path between
any two cells, so the maze has no loops. In Pac-Man mode, the maze has loops
and almost no dead ends, so a player can always find another way around the
monsters.

While the program runs, an interactive menu lets the user generate a new maze,
show or hide the shortest path, and change the wall colours.

The maze engine is also a reusable, installable Python package: `mazegen`.

## Instructions

### Installation

Work in a virtual environment, then install the development tools:

```bash
python3 -m venv .venv
source .venv/bin/activate
make install
```

### Usage

```bash
python3 a_maze_ing.py <config_file>
```

`make run` uses `config.txt`, a ready-to-use example configuration.

Other Makefile rules:

- `make debug`: run the program with the Python debugger (pdb)
- `make lint` / `make lint-strict`: check the code with flake8 and mypy
- `make test`: run the unit tests with pytest
- `make clean`: remove caches and build files

### Interactive menu

Once the maze is displayed, type a number and press Enter:

- `1`: generate a new random maze (the output file is updated)
- `2`: show or hide the shortest path from the entry to the exit
- `3`: change the wall colour
- `4`: quit

`Ctrl+C` and `Ctrl+D` also quit cleanly.

## Configuration file

The configuration file is a text file with one `KEY=VALUE` setting per line.
Lines starting with `#` are comments; empty lines are ignored.

| Key         | Required | Format            | Description                                     |
|-------------|----------|-------------------|-------------------------------------------------|
| WIDTH       | yes      | positive integer  | Number of columns (cells)                       |
| HEIGHT      | yes      | positive integer  | Number of rows (cells)                          |
| ENTRY       | yes      | `x,y`             | Entry cell (x = column, y = row, from 0)        |
| EXIT        | yes      | `x,y`             | Exit cell                                       |
| OUTPUT_FILE | yes      | file name         | File where the maze is written                  |
| PERFECT     | yes      | `True` or `False` | Perfect maze, or Pac-Man mode with loops        |
| SEED        | no       | integer           | Same seed gives the same maze; random if absent |

Rules:

- WIDTH and HEIGHT must be between 2 and 1000.
- ENTRY and EXIT must be inside the maze and must be different.
- The "42" pattern needs a maze of at least 9x7; in a smaller maze it is
  skipped and a message is shown.
- Pac-Man mode needs room for at least two loops: a 2x2 maze is refused.
- Any missing key or invalid value stops the program with an `Error: ...`
  message, without a traceback.

Example (`config.txt`):

```
# A-Maze-ing default configuration
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
```

## Output file format

Each cell is written as one hexadecimal digit. Each bit tells whether a wall
is closed (1) or open (0):

| Bit | Value | Wall  |
|-----|-------|-------|
| 0   | 1     | North |
| 1   | 2     | East  |
| 2   | 4     | South |
| 3   | 8     | West  |

For example, `9` = 8 + 1: the West and North walls are closed, East and South
are open. `F` means all four walls are closed (the "42" cells).

The file contains one line per row of the maze, then an empty line, then the
entry coordinates, the exit coordinates and the shortest path written with the
letters `N`, `E`, `S`, `W`.

## Maze generation algorithm

### Algorithm

The maze is carved with the **recursive backtracker** algorithm (randomized
depth-first search), written in an iterative way with an explicit stack:

1. Start with every wall closed. Push the entry cell on the stack and mark it
   as visited. The "42" cells are marked as visited from the start, so they
   stay closed.
2. Look at the cell on top of the stack and list its unvisited neighbours.
3. If there is at least one, pick one at random, remove the wall between the
   two cells, mark the neighbour as visited and push it on the stack.
4. If there is none (dead end), pop the cell: we step back to the previous
   cell and try again from there.
5. Stop when the stack is empty: every cell has been visited.

The iterative version avoids Python's recursion limit (about 1000 calls),
which a recursive version would reach on large mazes.

The random choices use `random.Random(seed)`, so the same seed always gives
the same maze.

The shortest path is then found with a **breadth-first search (BFS)**: it
explores the cells in order of distance from the entry, so the first time it
reaches the exit, the path is the shortest one.

### Why this algorithm

- **Perfect by construction**: a wall is only removed to reach a cell that has
  never been visited, so the carving never creates a loop, and since every
  cell is visited, every cell is reachable. The result is always a perfect
  maze, without any extra check.
- **Simple**: about fifteen lines of code, easy to understand, test and explain.
- **Fast**: a 100x100 maze is generated in about 0.03 seconds.
- **Nice-looking mazes**: it creates long, winding corridors, which make the
  maze interesting to solve.
- **Reproducible**: all random choices come from one seeded generator.

### Pac-Man mode (PERFECT=False)

The Pac-Man mode starts from a perfect maze, then changes it in two passes:

1. **Open dead ends** (`_open_dead_ends`): each dead end (a cell with three
   closed walls) gets one more wall opened, preferably towards a neighbour that
   is also a dead end, so one opening removes two dead ends. If an opening
   creates a fully open 3x3 area, it is undone and another wall is tried.
2. **Add loops** (`_add_loops`): if the maze still has fewer than two loops,
   random inner walls are opened until it has two, again without creating any
   3x3 open area.

The result has at least two loops, no open 3x3 area, and at most three dead
ends (inside the pockets of the "42" pattern). A maze too small to meet these
rules (2x2) is refused with an error.

## Reusable module: mazegen

### What is reusable

The whole maze engine lives in the `mazegen/` package. It only computes: it
never prints, never reads a file and never asks the user anything. Invalid
parameters raise a `ValueError`. This makes it usable in any other project
(a game, a web page, a graphical display...).

The rest of the repository is specific to A-Maze-ing and is not part of the
package: the config parser (`config_loader.py`), the terminal display
(`display.py`) and the program with its menu (`a_maze_ing.py`).

### Installation

The built package is at the root of the repository:

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

To build it again from the sources:

```bash
pip install build
python -m build
```

The package is then created in the `dist/` folder.

### Example

```python
from mazegen import MazeGenerator

maze = MazeGenerator(20, 15, entry=(0, 0), exit=(19, 14),
                     perfect=True, seed=42)
maze.generate()
path = maze.solve()           # e.g. "EESSE..."

print(path)
print(maze.has_wall(0, 0, "N"))   # True: the top border is always closed
```

### Main parameters, methods and attributes

`MazeGenerator(width, height, entry, exit, perfect=True, seed=None)`

| Parameter | Description                                               |
|-----------|-----------------------------------------------------------|
| `width`, `height` | Size of the maze in cells (at least 2)            |
| `entry`, `exit`   | `(x, y)` tuples, inside the maze and different    |
| `perfect`         | `True` for a perfect maze, `False` for Pac-Man mode |
| `seed`            | Integer for a reproducible maze, `None` for random |

| Method                  | Description                                                   |
|-------------------------|---------------------------------------------------------------|
| `generate()`            | Build the maze (perfect or Pac-Man)                           |
| `solve()`               | Return the shortest path as a string of `N`, `E`, `S`, `W`    |
| `has_wall(x, y, d)`     | `True` if the wall in direction `d` of cell `(x, y)` is closed |
| `neighbours(x, y)`      | List of `(direction, nx, ny)` for the cells next to `(x, y)`  |
| `in_bounds(x, y)`       | `True` if `(x, y)` is inside the maze                         |
| `count_loops()`         | Number of independent loops in the maze                       |
| `is_fully_connected()`  | `True` if every cell outside the "42" is reachable            |

| Attribute         | Description                                                     |
|-------------------|-----------------------------------------------------------------|
| `grid`            | `grid[y][x]`: the walls of each cell as a 4-bit number          |
| `path_cells`      | List of the `(x, y)` cells on the shortest path (after `solve`) |
| `pattern_cells`   | Set of the `(x, y)` cells of the "42" pattern                   |
| `pattern_skipped` | `True` if the maze was too small to draw the "42"              |

## Team and project management

### Roles

- **ttertrai (Thelma)**: project design and planning (task roadmap, split of
  the work), git workflow, configuration file parser (`config_loader.py`),
  terminal display and menu (her own version, written in parallel), reviews.
- **pthevaku (Priyangan)**: maze engine (`mazegen`: generation, 42 pattern,
  solving, Pac-Man mode, tests), output file, terminal display and menu (the
  version kept in the repository), packaging and documentation.

### Planning vs reality

We planned six days of work, split into two parallel parts: Partner A (the
maze engine) and Partner B (configuration, output file, display and
packaging), with three short sync meetings to plug the two halves together.

In reality, Thelma wrote the configuration parser, then the display while she
was travelling. Meanwhile, after finishing the engine, Priyangan also wrote
his own version of part B (output file, display, menu, packaging). The two
versions were very close, so we kept a single one in the repository: the one
built directly on top of the engine. Working on the same part in parallel
was not planned, but it meant both of us understood the whole project.

### What worked well / what could be improved

What worked well: splitting the project into two distinct parts, so each of
us had clear tasks. At the start, we also built a simple shared skeleton
together, which each of us could use as temporary code while the other part
was being finished.

What could be improved: our team dynamic. We should have talked more often.
For example, we could have swapped parts from time to time and tried to
continue each other's work, even without finishing it, just to understand
the other part better.

### Tools

- **git and GitHub**: to share the work and keep it safe (branches and pull
  requests)
- **VS Code**: code editor
- **venv**: an isolated Python environment for the project
- **flake8 and mypy**: code style and type checking, required by the subject
- **pytest**: unit tests of the maze engine
- **build**: to create the `mazegen` package
- **Claude (AI)**: to guide us, split the work and get unblocked (see below)

## Resources

### References

- [Maze generation: recursive backtracking — Jamis Buck](http://weblog.jamisbuck.org/2010/12/27/maze-generation-recursive-backtracking)
- [Maze generation algorithm — Wikipedia](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Breadth-first search — Wikipedia](https://en.wikipedia.org/wiki/Breadth-first_search)
- [Bitwise operators — Python documentation](https://docs.python.org/3/reference/expressions.html#binary-bitwise-operations)
- [random — Python documentation](https://docs.python.org/3/library/random.html)
- [ANSI escape code — Wikipedia](https://en.wikipedia.org/wiki/ANSI_escape_code)
- [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [PEP 8 — Style Guide for Python Code](https://peps.python.org/pep-0008/)
- [PEP 257 — Docstring Conventions](https://peps.python.org/pep-0257/)
- [mypy documentation](https://mypy.readthedocs.io/)
- [pytest documentation](https://docs.pytest.org/)

### How AI was used

- **Planning**: to split the project into two distinct, partly dependent
  parts, with a day-by-day roadmap for each of us.
- **Learning**: to explain the concepts and principles we needed (bitwise
  operations, depth-first search, BFS, ANSI codes, packaging...).
- **Code review**: to review our code, find bugs, and suggest clearer ways to
  write some parts. All the code was written or rewritten by us, and we can
  explain every line.
- **Summaries**: to write a summary of each big step of the project.
- **README**: to translate this README, originally written in French, into
  English, and to help write some sections ("Why this algorithm", "Reusable
  module", "Output file format").
