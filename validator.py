from datatypes import Coord
from exceptions import MazeSizeError
from typing import cast, TypeAlias

MazeGraph: TypeAlias = dict[Coord, list[Coord]]


def validate_parameters(
    width: int,
    height: int,
    entry: Coord,
    exit: Coord,
    perfect: bool,
    seed: int | None = None,
) -> None:
    """Validate maze dimensions, generation mode, and coordinates."""

    if type(width) is not int:
        raise ValueError("WIDTH must be an integer!")

    if type(height) is not int:
        raise ValueError("HEIGHT must be an integer!")

    if type(perfect) is not bool:
        raise ValueError("PERFECT must be a boolean!")

    _validate_coord_type("ENTRY", entry)
    _validate_coord_type("EXIT", exit)

    if seed is not None and type(seed) is not int:
        raise ValueError("SEED must be an integer or None!")

    if width <= 0 or height <= 0:
        raise MazeSizeError("Maze dimensions must be positive!")

    if width * height < 2:
        raise MazeSizeError("Maze must contain at least two cells!")

    if not perfect:
        max_cycles = (width - 1) * (height - 1)
        if max_cycles < 2:
            raise MazeSizeError(
                "Maze is too small for non-perfect generation!"
            )

    if entry == exit:
        raise ValueError("Entry and Exit mustn't overlap!")

    for point, (x, y) in (("ENTRY", entry), ("EXIT", exit)):
        if not (0 <= x < width and 0 <= y < height):
            raise ValueError(f"{point} ({x},{y}) is out of bounds!")


def _validate_coord_type(name: str, coord: object) -> None:
    """Ensure a coordinate is a tuple of two integers."""

    if not isinstance(coord, tuple):
        raise ValueError(f"{name} must be a tuple!")

    values = cast(tuple[object, ...], coord)

    if (
        len(values) != 2
        or any(type(value) is not int for value in values)
    ):
        raise ValueError(f"{name} must be a tuple of two integers!")
