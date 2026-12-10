import sys
from collections.abc import Mapping, Sequence
from itertools import groupby
from typing import TypeAlias
from datatypes import (
    GridSnapshot,
    Wall,
    Coord,
    GRID_CHARS,
    CELL_CHARS,
    COLOR_SETS,
)


StyledChar: TypeAlias = tuple[str, str]
Canvas: TypeAlias = list[list[StyledChar]]


class MazeRenderer:
    """Render mazes using Unicode box-drawing characters."""

    def __init__(
        self,
        cell_chars: Mapping[str, str] = CELL_CHARS,
    ) -> None:
        """Initialize the maze rendering settings."""

        self._chars = cell_chars
        self._color_index = 0
        self._colors = COLOR_SETS[self._color_index]

    def next_color(self) -> None:
        """Advance to the next color scheme."""

        self._color_index = (self._color_index + 1) % len(COLOR_SETS)
        self._colors = COLOR_SETS[self._color_index]

    def render(
        self,
        grid: GridSnapshot,
        entry: Coord,
        exit: Coord,
        path: Sequence[Coord] | None = None,
    ) -> None:
        """Render the maze with an optional solution path."""

        self._use_color = sys.stdout.isatty()
        self._grid = grid
        self._entry = entry
        self._exit = exit
        self._height = len(grid)
        self._width = len(grid[0])
        self._render_h = 2 * self._height + 1
        self._render_w = 4 * self._width + 1
        canvas: Canvas = [
            [(" ", "") for _ in range(self._render_w)]
            for _ in range(self._render_h)
        ]

        self._set_walls(canvas)
        self._set_junctions(canvas)
        self._set_path(canvas, path)
        print("\n".join(self._format_row(row) for row in canvas))

    def _set_walls(self, canvas: Canvas) -> None:
        """Stamp straight walls and 42 logo blocks onto the canvas."""

        h_wall = self._style_char(GRID_CHARS[10], "wall")
        v_wall = self._style_char(GRID_CHARS[5], "wall")
        logo = self._style_char(self._chars["logo"], "logo")

        for y, row in enumerate(self._grid):
            for x, cell in enumerate(row):
                cy, cx = 2 * y + 1, 4 * x + 2
                if cell.walls & Wall.NORTH:
                    for dx in (-1, 0, 1):
                        canvas[cy - 1][cx + dx] = h_wall
                if cell.walls & Wall.SOUTH:
                    for dx in (-1, 0, 1):
                        canvas[cy + 1][cx + dx] = h_wall
                if cell.walls & Wall.WEST:
                    canvas[cy][cx - 2] = v_wall
                if cell.walls & Wall.EAST:
                    canvas[cy][cx + 2] = v_wall
                if cell.is_logo:
                    for dx in (-1, 0, 1):
                        canvas[cy][cx + dx] = logo

    def _set_path(
        self,
        canvas: Canvas,
        path: Sequence[Coord] | None,
    ) -> None:
        """Stamp path markers, entry, and exit onto the canvas."""

        if path:
            path_char = self._style_char(self._chars["path"], "path")
            for px, py in path:
                canvas[2 * py + 1][4 * px + 2] = path_char
        entry_x, entry_y = self._entry
        canvas[2 * entry_y + 1][4 * entry_x + 2] = self._style_char(
            self._chars["entry"], "entry"
        )
        exit_x, exit_y = self._exit
        canvas[2 * exit_y + 1][4 * exit_x + 2] = self._style_char(
            self._chars["exit"], "exit"
        )

    def _set_junctions(self, canvas: Canvas) -> None:
        """Resolve wall intersections and rounded outer corners."""

        rounded: dict[Coord, str] = {
            (0, 0): "╭",
            (self._render_w - 1, 0): "╮",
            (0, self._render_h - 1): "╰",
            (self._render_w - 1, self._render_h - 1): "╯",
        }
        for y in range(0, self._render_h, 2):
            for x in range(0, self._render_w, 4):
                if (x, y) in rounded:
                    canvas[y][x] = self._style_char(
                        rounded[(x, y)], "wall"
                    )
                    continue
                mask = 0
                if y > 0 and canvas[y - 1][x][0] != " ":
                    mask |= Wall.NORTH
                if x + 1 < self._render_w and canvas[y][x + 1][0] != " ":
                    mask |= Wall.EAST
                if y + 1 < self._render_h and canvas[y + 1][x][0] != " ":
                    mask |= Wall.SOUTH
                if x > 0 and canvas[y][x - 1][0] != " ":
                    mask |= Wall.WEST
                canvas[y][x] = self._style_char(GRID_CHARS[mask], "wall")

    def _style_char(self, char: str, role: str) -> StyledChar:
        """Associate a character with its ANSI color code."""

        color = self._colors[role] if self._use_color and char != " " else ""
        return char, color

    @staticmethod
    def _format_row(row: list[StyledChar]) -> str:
        """Apply ANSI colors to consecutive characters of the same color."""

        parts: list[str] = []
        for color, group in groupby(row, key=lambda item: item[1]):
            text = "".join(char for char, _ in group)
            if color:
                parts.append(f"{color}{text}\033[0m")
            else:
                parts.append(text)
        return "".join(parts)
