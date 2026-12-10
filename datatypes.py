from enum import IntFlag
from dataclasses import dataclass
from typing import TypeAlias, Final


@dataclass
class Cell:
    """Represent a single maze cell."""

    walls: int = 0b1111
    is_logo: bool = False


@dataclass(frozen=True, slots=True)
class CellSnapshot:
    """Represent an immutable snapshot of a maze cell."""

    walls: int
    is_logo: bool


class Wall(IntFlag):
    """Represent cardinal cell walls as bitmask flags."""

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8


Grid: TypeAlias = tuple[tuple[Cell, ...], ...]

GridSnapshot: TypeAlias = tuple[tuple[CellSnapshot, ...], ...]

Coord: TypeAlias = tuple[int, int]

LOGO: tuple[str, ...] = (
    "o   ooo",
    "o     o",
    "ooo ooo",
    "  o o  ",
    "  o ooo",
)

DIRECTION_OFFSETS: Final[dict[Wall, Coord]] = {
    Wall.NORTH: (0, -1),
    Wall.EAST: (1, 0),
    Wall.SOUTH: (0, 1),
    Wall.WEST: (-1, 0),
}

OPPOSITE_WALLS: Final[dict[Wall, Wall]] = {
    Wall.NORTH: Wall.SOUTH,
    Wall.EAST: Wall.WEST,
    Wall.SOUTH: Wall.NORTH,
    Wall.WEST: Wall.EAST,
}

GRID_CHARS: Final[tuple[str, ...]] = (
    " ", "╵", "╶", "└",
    "╷", "│", "┌", "├",
    "╴", "┘", "─", "┴",
    "┐", "┤", "┬", "┼",
)

CELL_CHARS: Final[dict[str, str]] = {
    "entry": "●",
    "exit": "○",
    "logo": "█",
    "path": "p",
}

COLOR_SETS: Final[tuple[dict[str, str], ...]] = (
    {
        "wall": "\033[33m",
        "entry": "\033[95m",
        "exit": "\033[91m",
        "logo": "\033[93m",
        "path": "\033[36m",
    },
    {
        "wall": "\033[36m",
        "entry": "\033[92m",
        "exit": "\033[91m",
        "logo": "\033[94m",
        "path": "\033[93m",
    },
    {
        "wall": "",
        "entry": "",
        "exit": "",
        "logo": "",
        "path": "",
    },
)
