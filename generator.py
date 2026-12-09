import random
import warnings
from datatypes import Cell, Grid, LOGO
from validator import validate_parameters
from exceptions import LogoSizeWarning


class MazeGenerator:
    """Generate and manage rectangular mazes."""
    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
        perfect: bool = False,
        seed: int | None = None
    ) -> None:
        """Initialize maze parameters, random state, and grid."""
        validate_parameters(width, height, entry, exit, perfect)
        self._width = width
        self._height = height
        self._entry = entry
        self._exit = exit
        self._perfect = perfect
        self._rng = random.Random(seed)
        self._grid: Grid = self._create_grid()

# TODO: def generate(self) -> bool:

    def get_grid(self) -> Grid:
        """Return the current maze grid."""
        return self._grid

# TODO: def get_path()

    def _create_grid(self) -> Grid:
        """Initialize a fully closed grid with reserved logo cells."""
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
        logo_coords = {
            (x + x_off, y + y_off)
            for y, row in enumerate(LOGO)
            for x, char in enumerate(row)
            if char == "o"
        }
        self._validate_logo_coords(logo_coords)
        return logo_coords

    def _validate_logo_coords(
            self, logo_coords: set[tuple[int, int]]
    ) -> None:
        """Ensure the logo does not obstruct required maze cells."""
        protected_coords = {
            "ENTRY": self._entry,
            "EXIT": self._exit,
        }
        if not self._perfect:
            protected_coords.update({
                "TOP LEFT CORNER": (0, 0),
                "TOP RIGHT CORNER": (self._width - 1, 0),
                "BOTTOM LEFT CORNER": (0, self._height - 1),
                "BOTTOM RIGHT CORNER": (
                    self._width - 1, self._height - 1
                ),
                "CENTRE": (self._width // 2, self._height // 2),
            })
        for name, coord in protected_coords.items():
            if coord in logo_coords:
                raise ValueError(f"{name} {coord} overlaps the 42 logo!")
