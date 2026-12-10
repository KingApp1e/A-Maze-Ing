from datatypes import Coord
from exceptions import MazeSizeError

from typing import TypeAlias

from datatypes import (
    Grid,
    Wall,
    DIRECTION_OFFSETS,
    OPPOSITE_WALLS,
)
from exceptions import MazeGenerationError


MazeGraph: TypeAlias = dict[Coord, list[Coord]]


def validate_parameters(
    width: int,
    height: int,
    entry: Coord,
    exit: Coord,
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


def _build_graph(grid: Grid) -> MazeGraph:
    """Validate cell walls and build an adjacency graph."""
    height = len(grid)
    width = len(grid[0])
    graph: MazeGraph = {}

    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if not 0 <= cell.walls <= 15:
                raise MazeGenerationError(
                    f"Invalid wall mask at {(x, y)}!"
                )

            if cell.is_logo:
                if cell.walls != 15:
                    raise MazeGenerationError(
                        f"Logo cell {(x, y)} is not fully closed!"
                    )
            else:
                graph[(x, y)] = []

    for (x, y), neighbors in graph.items():
        cell = grid[y][x]

        for direction, (dx, dy) in DIRECTION_OFFSETS.items():
            nx, ny = x + dx, y + dy
            closed = bool(cell.walls & direction)

            if not (0 <= nx < width and 0 <= ny < height):
                if not closed:
                    raise MazeGenerationError(
                        f"Open exterior wall at {(x, y)}!"
                    )
                continue

            other = grid[ny][nx]
            opposite = OPPOSITE_WALLS[direction]

            if closed != bool(other.walls & opposite):
                raise MazeGenerationError(
                    f"Inconsistent walls between "
                    f"{(x, y)} and {(nx, ny)}!"
                )

            if not closed:
                neighbors.append((nx, ny))

    return graph


def _reachable_cells(
    graph: MazeGraph,
    entry: Coord,
) -> set[Coord]:
    """Find all maze cells reachable from the entry."""
    visited: set[Coord] = {entry}
    stack: list[Coord] = [entry]

    while stack:
        current = stack.pop()

        for neighbor in graph[current]:
            if neighbor not in visited:
                visited.add(neighbor)
                stack.append(neighbor)

    return visited


def _count_loops(graph: MazeGraph) -> int:
    """Count independent cycles in a connected maze graph."""
    edges = sum(len(neighbors) for neighbors in graph.values()) // 2

    return edges - len(graph) + 1


def _validate_open_areas(grid: Grid) -> None:
    """Reject fully open three-by-three maze areas."""
    height = len(grid)
    width = len(grid[0])

    for y in range(height - 2):
        for x in range(width - 2):
            east_open = all(
                not (grid[y + dy][x + dx].walls & Wall.EAST)
                for dy in range(3)
                for dx in range(2)
            )

            south_open = all(
                not (grid[y + dy][x + dx].walls & Wall.SOUTH)
                for dy in range(2)
                for dx in range(3)
            )

            if east_open and south_open:
                raise MazeGenerationError(
                    f"Fully open 3x3 area at {(x, y)}!"
                )


def _count_dead_ends(graph: MazeGraph) -> int:
    """Count dead ends with additional traversable neighbors."""
    dead_ends = 0

    for (x, y), neighbors in graph.items():
        if len(neighbors) != 1:
            continue

        available = sum(
            (x + dx, y + dy) in graph
            for dx, dy in DIRECTION_OFFSETS.values()
        )

        if available > 1:
            dead_ends += 1

    return dead_ends


def _validate_key_cells(
    graph: MazeGraph,
    width: int,
    height: int,
) -> None:
    """Ensure the required Pac-Man cells are traversable."""
    corners = {
        (0, 0),
        (width - 1, 0),
        (0, height - 1),
        (width - 1, height - 1),
    }

    if not corners.issubset(graph):
        raise MazeGenerationError("A corner is obstructed!")

    xs = {width // 2}
    ys = {height // 2}

    if width % 2 == 0:
        xs.add(width // 2 - 1)

    if height % 2 == 0:
        ys.add(height // 2 - 1)

    if not any((x, y) in graph for x in xs for y in ys):
        raise MazeGenerationError("The maze centre is obstructed!")


def validate_maze(
    grid: Grid,
    entry: Coord,
    exit: Coord,
    perfect: bool,
) -> None:
    """Validate the structure and playability of a generated maze."""
    if not grid or not grid[0]:
        raise MazeGenerationError("Maze grid is empty!")

    height = len(grid)
    width = len(grid[0])

    if any(len(row) != width for row in grid):
        raise MazeGenerationError("Maze grid is not rectangular!")

    graph = _build_graph(grid)

    if entry == exit:
        raise MazeGenerationError("Entry and exit overlap!")

    if entry not in graph or exit not in graph:
        raise MazeGenerationError("Invalid entry or exit!")

    if len(_reachable_cells(graph, entry)) != len(graph):
        raise MazeGenerationError("Maze is not fully connected!")

    loops = _count_loops(graph)

    if perfect and loops != 0:
        raise MazeGenerationError("Perfect maze contains loops!")

    if not perfect:
        if loops < 2:
            raise MazeGenerationError("Insufficient independent loops!")

        _validate_key_cells(graph, width, height)

        if _count_dead_ends(graph) > 2:
            raise MazeGenerationError("Too many real dead ends!")

    _validate_open_areas(grid)
