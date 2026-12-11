import random
from collections import deque
from validator import validate_parameters
from exceptions import (
    MazeGenerationError,
    LogoOverlapError,
)
from datatypes import (
    Cell,
    CellSnapshot,
    Grid,
    GridSnapshot,
    Coord,
    SolutionPath,
    Wall,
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
        self._grid: Grid = ()
        self._path: SolutionPath = ()
        self._has_logo: bool = True

    def generate(self) -> None:
        """Generate a new maze from the configured parameters."""

        self._path = ()
        self._grid = ()

        try:
            self._grid = self._create_grid()

            self._generate_perfect()
            if not self._perfect:
                self._braid_maze()
            try:
                self._grid = self._create_grid()

                self._generate_perfect()
                if not self._perfect:
                    self._braid_maze()
                self._path = self._solve_maze()
            finally:
                if not self._path:
                    self._grid = ()
            self._path = self._solve_maze()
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
    def path(self) -> tuple[Coord, ...]:
        """Return the shortest path from entry to exit."""

        if not self._path:
            raise MazeGenerationError("No solution is available!")

        return self._path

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

    def _creates_open_square(
        self,
        coordinate: Coord,
        direction: Wall,
    ) -> bool:
        """Check wether removing a wall would form a 2x2 open area."""

        if direction in (Wall.NORTH, Wall.SOUTH):
            perp_dirs = (Wall.WEST, Wall.EAST)
        else:
            perp_dirs = (Wall.NORTH, Wall.SOUTH)

        neighbor = self._get_neighbor(coordinate, direction)

        for side in perp_dirs:
            side_coord = self._get_neighbor(coordinate, side)
            if not self._in_bounds(side_coord):
                continue
            cell = self._get_cell(coordinate)
            other = self._get_cell(neighbor)
            side_cell = self._get_cell(side_coord)
            if (
                not cell.has_wall(side)
                and not other.has_wall(side)
                and not side_cell.has_wall(direction)
            ):
                return True

        return False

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

    def _braid_maze(self) -> None:
        """Remove dead ends to introduce loops into a perfect maze."""

        coords: list[Coord] = [
            (x, y)
            for y in range(self._height)
            for x in range(self._width)
            if not self._grid[y][x].is_logo
        ]
        self._rng.shuffle(coords)

        for coord in coords:
            cell = self._get_cell(coord)
            if not cell.is_dead_end:
                continue

            closed_neighbors: list[tuple[Coord, Wall]] = [
                (neighbor, direction)
                for neighbor, direction in self._get_neighbors(coord)
                if cell.has_wall(direction)
                and not self._creates_open_square(coord, direction)
            ]
            if not closed_neighbors:
                continue

            dead_end_neighbors = [
                (neighbor, direction)
                for neighbor, direction in closed_neighbors
                if self._get_cell(neighbor).is_dead_end
            ]
            candidates = dead_end_neighbors or closed_neighbors
            _, chosen_direction = self._rng.choice(candidates)
            self._remove_wall(coord, chosen_direction)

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
