import random
import warnings
from dataclasses import dataclass
from typing import TypeAlias


class MazeSizeError(Exception):
    """Raised when a valid maze cannot be generated."""


class LogoSizeWarning(UserWarning):
    """Indicate insufficient space for the 42 logo."""


@dataclass
class Cell:
    """Represent a single maze cell."""
    walls: int = 0b1111
    is_logo: bool = False


Grid: TypeAlias = tuple[tuple[Cell, ...], ...]

LOGO: tuple[str, ...] = (
    "o   ooo",
    "o     o",
    "ooo ooo",
    "  o o  ",
    "  o ooo"
)


class MazeGenerator:
    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
        perfect: bool = False,
        seed: int | None = None
    ):
        self._width = width
        self._height = height
        self._entry = entry
        self._exit = exit
        self._perfect = perfect
        self._rng = random.Random(seed)
        self._grid: Grid = self._create_grid()

    def _create_grid(self) -> Grid:
        """Initialize a grid of fully closed cells."""
        logo_coords = self._get_logo_coords()

        return tuple(
            tuple(
                Cell(is_logo=(x, y) in logo_coords)
                for x in range(self._width)
            )
            for y in range(self._height)
        )

    def _get_logo_coords(self) -> set[tuple[int, int]]:
        """Calculate the coordinates of the centered 42 logo."""
        logo_width = len(LOGO[0])
        logo_height = len(LOGO)

        if self._width < logo_width or self._height < logo_height:
            warnings.warn(
                "Maze is too small for the 42 Logo, ommitting it!",
                LogoSizeWarning
            )
            return set()

        x_off = (self._width - logo_width) // 2
        y_off = (self._height - logo_height) // 2
        return {
            (x + x_off, y + y_off)
            for y, row in enumerate(LOGO)
            for x, char in enumerate(row)
            if char == "o"
        }

    # TODO: def generate(daMaze: Maze) -> bool:
