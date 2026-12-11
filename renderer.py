import sys
from itertools import groupby, pairwise
from collections.abc import Mapping
from typing import TypeAlias, Final
from datatypes import (
    GridSnapshot,
    Coord,
    SolutionPath,
    Wall,
)

StyledChar: TypeAlias = tuple[str, str]

Canvas: TypeAlias = list[list[StyledChar]]

_GRID_CHARS: Final[tuple[str, ...]] = (
    " ", "╵", "╶", "╰",
    "╷", "│", "╭", "├",
    "╴", "╯", "─", "┴",
    "╮", "┤", "┬", "┼",
)

_CELL_CHARS: Final[dict[str, str]] = {
    "entry": "●",
    "exit": "○",
    "logo": "╠╬╣",
}

_COLOR_SETS: Final[tuple[dict[str, str], ...]] = (
    # 1. Lesbian Pride
    {
        "wall": "\033[38;5;231m",
        "entry": "\033[38;5;202m",
        "exit": "\033[38;5;162m",
        "logo": "\033[38;5;208m",
        "path": "\033[38;5;212m",
    },
    # 2. Asexual Pride
    {
        "wall": "\033[38;5;240m",
        "entry": "\033[38;5;183m",
        "exit": "\033[38;5;246m",
        "logo": "\033[38;5;129m",
        "path": "\033[38;5;231m",
    },
    # 3. Trans Pride
    {
        "wall": "\033[38;5;218m",
        "entry": "\033[38;5;81m",
        "exit": "\033[38;5;211m",
        "logo": "\033[38;5;117m",
        "path": "\033[38;5;231m",
    },
    # 4. Aroace Sunset
    {
        "wall": "\033[38;5;75m",
        "entry": "\033[38;5;231m",
        "exit": "\033[38;5;33m",
        "logo": "\033[38;5;214m",
        "path": "\033[38;5;220m",
    },
    # 5. Toxic Neon
    {
        "wall": "\033[38;5;27m",
        "entry": "\033[38;5;226m",
        "exit": "\033[38;5;202m",
        "logo": "\033[38;5;118m",
        "path": "\033[38;5;198m",
    },
    # 6. Monochrome
    {
        "wall": "",
        "entry": "",
        "exit": "",
        "logo": "",
        "path": "\033[38;5;231m",
    },
)


class MazeRenderer:
    """Render mazes using Unicode box-drawing characters."""

    def __init__(
        self,
    ) -> None:
        """Initialize the maze rendering settings."""

        self._chars = _CELL_CHARS
        self._color_index = 0

    @property
    def _colors(self) -> Mapping[str, str]:
        """Return the currently selected color scheme."""

        return _COLOR_SETS[self._color_index]

    def next_color(self) -> None:
        """Advance to the next color scheme."""

        self._color_index = (self._color_index + 1) % len(_COLOR_SETS)

    def render(
        self,
        grid: GridSnapshot,
        entry: Coord,
        exit: Coord,
        path: SolutionPath | None = None,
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

        h_wall = self._style_char(_GRID_CHARS[10], "wall")
        v_wall = self._style_char(_GRID_CHARS[5], "wall")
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
                    for dx, char in zip((-1, 0, 1), self._chars["logo"]):
                        canvas[cy][cx + dx] = self._style_char(char, "logo")

    def _set_junctions(self, canvas: Canvas) -> None:
        """Resolve wall intersections and rounded outer corners."""

        for y in range(0, self._render_h, 2):
            for x in range(0, self._render_w, 4):
                mask = 0
                for direction in Wall:
                    dx, dy = direction.offset
                    nx, ny = x + dx, y + dy

                    if (
                        0 <= nx < self._render_w
                        and 0 <= ny < self._render_h
                        and canvas[ny][nx][0] != " "
                    ):
                        mask |= direction
                canvas[y][x] = self._style_char(_GRID_CHARS[mask], "wall")

    def _set_path(
        self,
        canvas: Canvas,
        path: SolutionPath | None,
    ) -> None:
        """Stamp a continous solution path, entry, and exit onto the canvas."""

        if path:
            h_path = self._style_char(_GRID_CHARS[10], "path")
            v_path = self._style_char(_GRID_CHARS[5], "path")

            for (x1, y1), (x2, y2) in pairwise(path):
                cy, cx = 2 * y1 + 1, 4 * x1 + 2
                if x2 - x1 == 1:
                    for step in (1, 2, 3):
                        canvas[cy][cx + step] = h_path
                elif x2 - x1 == -1:
                    for step in (1, 2, 3):
                        canvas[cy][cx - step] = h_path
                elif y2 - y1 == 1:
                    canvas[cy + 1][cx] = v_path
                elif y2 - y1 == -1:
                    canvas[cy - 1][cx] = v_path

            for x1, y1 in path:
                cy, cx = 2 * y1 + 1, 4 * x1 + 2
                mask = 0
                if canvas[cy - 1][cx] == v_path:
                    mask |= Wall.NORTH
                if canvas[cy][cx + 1] == h_path:
                    mask |= Wall.EAST
                if canvas[cy + 1][cx] == v_path:
                    mask |= Wall.SOUTH
                if canvas[cy][cx - 1] == h_path:
                    mask |= Wall.WEST
                if mask.bit_count() == 2:
                    canvas[cy][cx] = self._style_char(
                        _GRID_CHARS[mask],
                        "path",
                    )

        entry_x, entry_y = self._entry
        canvas[2 * entry_y + 1][4 * entry_x + 2] = self._style_char(
            self._chars["entry"], "entry"
        )
        exit_x, exit_y = self._exit
        canvas[2 * exit_y + 1][4 * exit_x + 2] = self._style_char(
            self._chars["exit"], "exit"
        )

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
