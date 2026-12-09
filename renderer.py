from collections.abc import Mapping, Sequence
from datatypes import (
    Grid, Wall, Coord, GRID_CHARS, CELL_CHARS
)


class MazeRenderer:
    """bla"""
    def __init__(
        self,
        grid: Grid,
        entry: Coord,
        exit: Coord,
        cell_chars: Mapping[str, str] = CELL_CHARS,
    ) -> None:
        """bla"""
        self._grid = grid
        self._entry = entry
        self._exit = exit
        self._chars = cell_chars
        self._height = len(grid)
        self._width = len(grid[0])
        self._render_h = 2 * self._height + 1
        self._render_w = 4 * self._width + 1

    def render(self, path: Sequence[Coord] | None = None) -> None:
        """"""
        canvas: list[list[str]] = [
            [" " for _ in range(self._render_w)]
            for _ in range(self._render_h)
        ]
        self._set_walls(canvas)
        self._set_path(canvas, path)
        self._set_corners(canvas)
        print("\n".join("".join(row) for row in canvas))

    def _set_walls(self, canvas: list[list[str]]) -> None:
        """"""
        for y, row in enumerate(self._grid):
            for x, cell in enumerate(row):
                cy, cx = 2 * y + 1, 4 * x + 2
                if cell.walls & Wall.NORTH:
                    for dx in (-1, 0, 1):
                        canvas[cy - 1][cx + dx] = GRID_CHARS[10]
                if cell.walls & Wall.SOUTH:
                    for dx in (-1, 0, 1):
                        canvas[cy + 1][cx + dx] = GRID_CHARS[10]
                if cell.walls & Wall.WEST:
                    canvas[cy][cx - 2] = GRID_CHARS[5]
                if cell.walls & Wall.EAST:
                    canvas[cy][cx + 2] = GRID_CHARS[5]
                if cell.is_logo:
                    for dx in (-1, 0, 1):
                        canvas[cy][cx + dx] = CELL_CHARS["logo"]

    def _set_path(
            self,
            canvas: list[list[str]],
            path: Sequence[Coord] | None
    ) -> None:
        """"""
        if path:
            for px, py in path:
                canvas[2 * py + 1][4 * px + 2] = self._chars["path"]
        entry_x, entry_y = self._entry
        canvas[2 * entry_y + 1][4 * entry_x + 2] = CELL_CHARS["entry"]
        exit_x, exit_y = self._exit
        canvas[2 * exit_y + 1][4 * exit_x + 2] = CELL_CHARS["exit"]

    def _set_corners(self, canvas: list[list[str]]) -> None:
        """"""
        rounded: dict[Coord, str] = {
            (0, 0): "╭",
            (0, self._render_w - 1): "╮",
            (self._render_h - 1, 0): "╰",
            (self._render_h - 1, self._render_w - 1): "╯",
        }
        for y in range(0, self._render_h, 2):
            for x in range(0, self._render_w, 4):
                if (y, x) in rounded:
                    canvas[y][x] = rounded[(y, x)]
                    continue
                mask = 0
                if y > 0 and canvas[y - 1][x] != " ":
                    mask |= Wall.NORTH
                if x + 1 < self._render_w and canvas[y][x + 1] != " ":
                    mask |= Wall.EAST
                if y + 1 < self._render_h and canvas[y + 1][x] != " ":
                    mask |= Wall.SOUTH
                if x > 0 and canvas[y][x - 1] != " ":
                    mask |= Wall.WEST
                canvas[y][x] = GRID_CHARS[mask]
