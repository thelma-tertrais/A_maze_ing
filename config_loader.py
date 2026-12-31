'''Load and validate configuration file'''

from dataclasses import dataclass


class ConfigError(Exception):
    """Raised when config file missing or invalid"""


@dataclass
class Config:
    """Validated maze config."""

    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None


MANDATORY_KEYS = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")
OPTIONAL_KEYS = ("SEED",)


def read_lines(path: str) -> list[str]:
    """Return the line of the file. Raise ConfigError if it can't be read"""
    try:
        with open(path, encoding="utf-8-sig") as file:
            return file.read().splitlines()
    except OSError as error:
        raise ConfigError(
            f"cannot read config file '{path}': {error.strerror}"
            ) from error


def parse_lines(lines: list[str]) -> dict[str, tuple[str, int]]:
    """Turn lines into {KEY: (value, line_number)

    Skip empty lines and comments.
    Raise ConfigError on a line without '=' or a duplicate key"""

    entries: dict[str, tuple[str, int]] = {}
    for number, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition("=")
        key = key.strip()
        value = value.strip()
        if not separator or not key:
            raise ConfigError(
                f"line {number}: expected KEY=VALUE, got '{line}'"
            )
        if key in entries:
            first_line = entries[key][1]
            raise ConfigError(
                f"line {number}: duplicate key {key} "
                f"(first defined on line {first_line})"
            )
        entries[key] = (value, number)
    return entries


def parse_positive_int(key: str, value: str, line: int) -> int:
    """Convert value to an int > 0, or raise ConfigError."""

    message = (f"line {line}: {key} must be a positive integer, got '{value}'")
    try:
        number = int(value)
    except ValueError:
        raise ConfigError(message) from None
    if number <= 0:
        raise ConfigError(message)
    return number


def parse_coords(key: str, value: str, line: int) -> tuple[int, int]:
    """Convert value 'x,y' to (x, y), or raise ConfigError."""

    message = f"line {line}: {key} must be in the form x,y, got '{value}'"
    parts = value.split(",")
    if len(parts) != 2:
        raise ConfigError(message)
    try:
        x = int(parts[0])
        y = int(parts[1])
    except ValueError:
        raise ConfigError(message) from None
    return (x, y)


def parse_bool(key: str, value: str, line: int) -> bool:
    """Convert 'True'/'False' to a bool, or raise ConfigError."""

    if value == "True":
        return True
    if value == "False":
        return False
    raise ConfigError(
        f"line {line}: {key} must be True or False, got '{value}'"
    )


def load_config(path: str) -> Config:
    """Read, check and return the configuration. Raise ConfigError on error."""

    entries = parse_lines(read_lines(path))

    for key, (_, number) in entries.items():
        if key not in MANDATORY_KEYS and key not in OPTIONAL_KEYS:
            raise ConfigError(f"line {number}: unknown key {key}")

    missing = [key for key in MANDATORY_KEYS if key not in entries]
    if missing:
        raise ConfigError(
            "missing mandatory key(s): " + ", ".join(missing)
            )

    width = parse_positive_int("WIDTH", *entries["WIDTH"])
    height = parse_positive_int("HEIGHT", *entries["HEIGHT"])
    if width > 1000 or height > 1000:
        raise ConfigError("WIDTH and HEIGHT must be at most 1000")
    entry = parse_coords("ENTRY", *entries["ENTRY"])
    exit_pos = parse_coords("EXIT", *entries["EXIT"])
    perfect = parse_bool("PERFECT", *entries["PERFECT"])

    output_file, output_line = entries["OUTPUT_FILE"]
    if not output_file:
        raise ConfigError(f"line {output_line}: OUTPUT_FILE is empty")

    seed: int | None = None
    if "SEED" in entries:
        seed_text, seed_line = entries["SEED"]
        try:
            seed = int(seed_text)
        except ValueError:
            raise ConfigError(
                f"line {seed_line}: SEED must be an integer, "
                f"got '{seed_text}'"
            ) from None

    for name, (x, y) in (("ENTRY", entry), ("EXIT", exit_pos)):
        if not (0 <= x < width and 0 <= y < height):
            raise ConfigError(
                f"{name} ({x}, {y}) is outside the maze ({width}x{height})"
            )
    if entry == exit_pos:
        raise ConfigError("ENTRY and EXIT must be different cells")

    return Config(
        width=width,
        height=height,
        entry=entry,
        exit=exit_pos,
        output_file=output_file,
        perfect=perfect,
        seed=seed,
    )
