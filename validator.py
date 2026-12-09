from exceptions import MazeSizeError


def validate_parameters(
    width: int,
    height: int,
    entry: tuple[int, int],
    exit: tuple[int, int],
    perfect: bool,
) -> None:
    """Validate maze dimensions, generation mode, and coordinates."""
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
