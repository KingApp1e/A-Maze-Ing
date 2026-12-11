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


Grid: TypeAlias = tuple[tuple[Cell, ...], ...]

GridSnapshot: TypeAlias = tuple[tuple[CellSnapshot, ...], ...]

Coord: TypeAlias = tuple[int, int]

SolutionPath: TypeAlias = tuple[Coord, ...]


class Wall(IntFlag):
    """Represent cardinal cell walls as bitmask flags."""

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8

    @property
    def offset(self) -> Coord:
        """Return the coordinate offset of the direction."""

        if self not in _DIRECTION_OFFSETS:
            raise ValueError("Expected a single cardinal direction!")
        return _DIRECTION_OFFSETS[self]

    @property
    def opposite(self) -> Wall:
        """Return the opposite cardinal direction."""

        if self not in _OPPOSITE_WALLS:
            raise ValueError("Expected a single cardinal direction!")
        return _OPPOSITE_WALLS[self]


_DIRECTION_OFFSETS: Final[dict[Wall, Coord]] = {
    Wall.NORTH: (0, -1),
    Wall.EAST: (1, 0),
    Wall.SOUTH: (0, 1),
    Wall.WEST: (-1, 0),
}

_OPPOSITE_WALLS: Final[dict[Wall, Wall]] = {
    Wall.NORTH: Wall.SOUTH,
    Wall.EAST: Wall.WEST,
    Wall.SOUTH: Wall.NORTH,
    Wall.WEST: Wall.EAST,
}
