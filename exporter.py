from pathlib import Path
from typing import Final
from itertools import pairwise
from datatypes import GridSnapshot, Coord, SolutionPath

_DIRECTION_LETTERS: Final[dict[Coord, str]] = {
    (0, -1): "N",
    (1, 0): "E",
    (0, 1): "S",
    (-1, 0): "W",
}


def _encode_path(path: SolutionPath) -> str:
    """Convert consecutive path coordinates into cardinal directions."""

    directions: list[str] = []

    for (x1, y1), (x2, y2) in pairwise(path):
        offset = (x2 - x1, y2 - y1)
        direction = _DIRECTION_LETTERS.get(offset)
        if direction is None:
            raise ValueError(f"Invalid solution step: {offset}!")
        directions.append(direction)

    return "".join(directions)


def export_maze(
    dest: Path,
    grid: GridSnapshot,
    entry: Coord,
    exit: Coord,
    path: SolutionPath,
) -> None:
    """Write the maze and its shortest solution in hexadecimal format."""

    if not path or path[0] != entry or path[-1] != exit:
        raise ValueError("Invalid solution endpoints!")

    solution = _encode_path(path)

    with dest.open("w", encoding="utf-8", newline="\n") as file:
        for row in grid:
            file.write("".join(f"{cell.walls:X}" for cell in row) + "\n")

        file.write(f"\n{entry[0]},{entry[1]}\n")
        file.write(f"{exit[0]},{exit[1]}\n")
        file.write(f"{solution}\n")
