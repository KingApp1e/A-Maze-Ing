from enum import IntFlag
from dataclasses import dataclass
from typing import TypeAlias, Final


@dataclass
class Cell:
    """Represent a single maze cell."""
    walls: int = 0b1111
    is_logo: bool = False


class Wall(IntFlag):
    """Represent cardinal cell walls as bitmask flags."""
    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8


Grid: TypeAlias = tuple[tuple[Cell, ...], ...]
Coord: TypeAlias = tuple[int, int]

LOGO: tuple[str, ...] = (
    "o   ooo",
    "o     o",
    "ooo ooo",
    "  o o  ",
    "  o ooo"
)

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
