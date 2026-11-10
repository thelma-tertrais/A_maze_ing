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


def read_lines(path: str) -> list[str]:
    """Return the line of the file. Raise ConfigError if it can't be read"""
    try:
        with open(path, encoding="utf-8") as file:
            return file.read().splitlines()
    except OSError as error:
        raise ConfigError(f"cannot read config file '{
            path}: {error.strerror}") from error


def parse_lines(lines: list[str]) -> dict[str, tuple[str, int]]:
    """Turn lines into {KEY: (value, line_number)
    }, Raise ConfigError on a line without '='"""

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
