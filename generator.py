import random
from collections import deque
from validator import validate_parameters
from exceptions import (
    MazeGenerationError,
    LogoOverlapError,
)
from datatypes import (
    Wall,
    Cell,
    CellSnapshot,
    Grid,
    GridSnapshot,
    Coord,
    SolutionPath,
)

_LOGO: tuple[str, ...] = (
    "o   ooo",
    "o     o",
    "ooo ooo",
    "  o o  ",
    "  o ooo",
)


class MazeGenerator:
    """Generate and manage rectangular mazes."""

    def __init__(
        self,
        width: int,
        height: int,
        entry: Coord,
        exit: Coord,
        perfect: bool = False,
        seed: int | None = None,
    ) -> None:
        """Initialize maze parameters, random state, and grid."""

        validate_parameters(
            width,
            height,
            entry,
            exit,
            perfect,
            seed,
        )
        self._width = width
        self._height = height
        self._entry = entry
        self._exit = exit
        self._perfect = perfect
        self._rng = random.Random(seed)
        self._has_logo: bool = True
        self._grid: Grid = ()
        self._path: SolutionPath = ()

    def generate(self) -> None:
        """Generate a new maze from the configured parameters."""

        self._grid = self._path = ()

        try:
            for _ in range(1 if self._perfect else 50):
                self._grid = self._create_grid()
                self._generate_perfect()
                if self._perfect or self._braid_maze():
                    self._path = self._solve_maze()
                    return
            raise MazeGenerationError("Maze braiding failed!")
        finally:
            if not self._path:
                self._grid = ()

    def get_grid(self) -> GridSnapshot:
        """Return an immutable snapshot of the current maze grid."""

        if not self._grid:
            raise MazeGenerationError("No maze has been generated yet!")

        return tuple(
            tuple(
                CellSnapshot(cell.walls, cell.is_logo)
                for cell in row
            )
            for row in self._grid
        )

    @property
    def width(self) -> int:
        """Return the maze width."""

        return self._width

    @property
    def height(self) -> int:
        """Return the maze height."""

        return self._height

    @property
    def entry(self) -> Coord:
        """Return the entry coordinates."""

        return self._entry

    @property
    def exit(self) -> Coord:
        """Return the exit coordinates."""

        return self._exit

    @property
    def perfect(self) -> bool:
        """Indicate whether perfect generation is configured."""

        return self._perfect

    @property
    def has_logo(self) -> bool:
        """Indicate whether the maze includes the 42 logo."""

        return self._has_logo

    @property
    def path(self) -> SolutionPath:
        """Return the shortest path from entry to exit."""

        if not self._path:
            raise MazeGenerationError("No solution is available!")

        return self._path

    def _validate_logo_coords(
            self,
            logo_coords: set[Coord],
    ) -> None:
        """Ensure the entry and exit do not overlap the logo."""

        for name, coord in (
            ("ENTRY", self._entry),
            ("EXIT", self._exit),
        ):
            if coord in logo_coords:
                raise LogoOverlapError(
                    f"{name} {coord} overlaps the 42 logo!"
                )

    def _get_logo_coords(self) -> set[Coord]:
        """Calculate the coordinates of the centered 42 logo."""

        logo_width = len(_LOGO[0])
        logo_height = len(_LOGO)

        if (
            self._width < logo_width + 2
            or self._height < logo_height + 2
        ):
            self._has_logo = False
            return set()

        x_off = (self._width - logo_width) // 2
        y_off = (self._height - logo_height) // 2
        logo_coords = {
            (x + x_off, y + y_off)
            for y, row in enumerate(_LOGO)
            for x, char in enumerate(row)
            if char == "o"
        }

        self._validate_logo_coords(logo_coords)

        return logo_coords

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

    def _in_bounds(self, coordinate: Coord) -> bool:
        """Check whether a coordinate lies within the maze."""

        x, y = coordinate

        return 0 <= x < self._width and 0 <= y < self._height

    def _get_cell(self, coordinate: Coord) -> Cell:
        """Return the cell at the specified maze coordinate."""

        if not self._in_bounds(coordinate):
            raise ValueError(f"Coordinate {coordinate} is out of bounds!")

        x, y = coordinate

        return self._grid[y][x]

    def _get_neighbor(self, coordinate: Coord, direction: Wall) -> Coord:
        """Calculate the neighboring coordinate in a given direction."""

        x, y = coordinate
        dx, dy = direction.offset

        return x + dx, y + dy

    def _get_neighbors(self, coordinate: Coord) -> list[tuple[Coord, Wall]]:
        """Return all neighboring cells eligible for carving."""

        if self._get_cell(coordinate).is_logo:
            return []

        neighbors: list[tuple[Coord, Wall]] = []

        for direction in Wall:
            neighbor = self._get_neighbor(coordinate, direction)

            if (
                self._in_bounds(neighbor)
                and not self._get_cell(neighbor).is_logo
            ):
                neighbors.append((neighbor, direction))

        return neighbors

    def _get_open_neighbors(self, coordinate: Coord) -> list[Coord]:
        """Return neighboring cells reachable through open passages."""

        cell = self._get_cell(coordinate)
        neighbors: list[Coord] = []

        for neighbor, direction in self._get_neighbors(coordinate):
            other = self._get_cell(neighbor)

            if not (cell.walls & direction):
                if not (other.walls & direction.opposite):
                    neighbors.append(neighbor)

        return neighbors

    def _remove_wall(self, coordinate: Coord, direction: Wall) -> None:
        """Open a shared wall between two neighboring cells."""

        cell = self._get_cell(coordinate)
        neighbor_coord = self._get_neighbor(coordinate, direction)
        neighbor = self._get_cell(neighbor_coord)

        if cell.is_logo or neighbor.is_logo:
            raise ValueError("Cannot carve through the 42 logo!")

        cell.remove_wall(direction)
        neighbor.remove_wall(direction.opposite)

    def _generate_perfect(self) -> None:
        """Generate a perfect maze using randomized iterative DFS."""

        stack: list[Coord] = [self._entry]
        visited: set[Coord] = {self._entry}

        while stack:
            current = stack[-1]
            neighbors = [
                (neighbor, direction)
                for neighbor, direction in self._get_neighbors(current)
                if neighbor not in visited
            ]

            if not neighbors:
                stack.pop()
                continue
            neighbor, direction = self._rng.choice(neighbors)
            self._remove_wall(current, direction)
            visited.add(neighbor)
            stack.append(neighbor)

        expected = sum(
            1
            for row in self._grid
            for cell in row
            if not cell.is_logo
        )

        if len(visited) != expected:
            raise MazeGenerationError(
                "Not all traversable maze cells could be reached!"
            )

    def _would_create_open_area(
        self,
        coord: Coord,
        direction: Wall,
    ) -> bool:
        """Check whether opening an east or south wall creates a 3x3 area."""

        x, y = coord
        dx, dy = direction.offset

        for top in range(y - 2 + dy, y + 1):
            for left in range(x - 2 + dx, x + 1):
                if not (
                    self._in_bounds((left, top))
                    and self._in_bounds((left + 2, top + 2))
                ):
                    continue

                walls = sum(
                    self._grid[top + j][left + i].has_wall(Wall.EAST)
                    for j in range(3)
                    for i in range(2)
                ) + sum(
                    self._grid[top + j][left + i].has_wall(Wall.SOUTH)
                    for j in range(2)
                    for i in range(3)
                )

                if walls == 1:
                    return True

        return False

    def _braid_maze(self) -> bool:
        """Introduce loops and eliminate excessive dead ends."""

        candidates: list[tuple[Coord, Coord, Wall]] = []
        dead_ends = 0
        loops = 0

        for y, row in enumerate(self._grid):
            for x, cell in enumerate(row):
                if cell.is_logo:
                    continue

                coord = (x, y)
                neighbors = self._get_neighbors(coord)

                if cell.is_dead_end and len(neighbors) > 1:
                    dead_ends += 1

                for neighbor, direction in neighbors:
                    if (
                        direction in (Wall.EAST, Wall.SOUTH)
                        and cell.has_wall(direction)
                    ):
                        candidates.append((coord, neighbor, direction))

        self._rng.shuffle(candidates)

        for coord, neighbor, direction in candidates:
            if loops >= 2 and dead_ends <= 2:
                break

            removed = (
                int(self._get_cell(coord).is_dead_end)
                + int(self._get_cell(neighbor).is_dead_end)
            )

            if loops >= 2 and removed == 0:
                continue

            if self._would_create_open_area(coord, direction):
                continue

            self._remove_wall(coord, direction)
            dead_ends -= removed
            loops += 1

        return loops >= 2 and dead_ends <= 2

    def _reconstruct_path(
        self,
        parents: dict[Coord, Coord | None],
    ) -> SolutionPath:
        """Reconstruct the solution from the predecessor mapping."""

        path: list[Coord] = []
        current: Coord | None = self._exit

        while current is not None:
            path.append(current)
            current = parents[current]
        path.reverse()

        return tuple(path)

    def _solve_maze(self) -> SolutionPath:
        """Find the shortest path using breadth-first search."""

        queue: deque[Coord] = deque([self._entry])
        parents: dict[Coord, Coord | None] = {
            self._entry: None,
        }

        while queue:
            current = queue.popleft()

            if current == self._exit:
                break
            for neighbor in self._get_open_neighbors(current):
                if neighbor not in parents:
                    parents[neighbor] = current
                    queue.append(neighbor)
        if self._exit not in parents:
            raise MazeGenerationError("No path to the exit exists!")

        return self._reconstruct_path(parents)
