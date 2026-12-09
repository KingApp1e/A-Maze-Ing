from dataclasses import dataclass
from enum import IntFlag
from typing import TypeAlias


class Wall(IntFlag):
    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8


@dataclass
class Cell:
    walls: int = 0b1111
    is_logo: bool = False


Grid: TypeAlias = tuple[tuple[Cell, ...], ...]


def renderer() -> None:

    dummy_grid: Grid = (
        (
            Cell(walls=Wall.NORTH | Wall.WEST),
            Cell(walls=Wall.NORTH | Wall.EAST | Wall.SOUTH),
        ),
        (
            Cell(walls=Wall.EAST | Wall.SOUTH | Wall.WEST),
            Cell(walls=0b1111, is_logo=True),
        ),
    )

    height = len(dummy_grid)
    width = len(dummy_grid[0])
    render_h = 2 * height + 1
    render_w = 4 * width + 1

    canvas: list[list[str]] = [
        [" " for _ in range(render_w)] for _ in range(render_h)
    ]

    for y, row in enumerate(dummy_grid):
        for x, cell in enumerate(row):
            cy, cx = 2 * y + 1, 4 * x + 2
            if cell.walls & Wall.NORTH:
                canvas[cy - 1][cx] = "─"
                canvas[cy - 1][cx + 1] = "─"
                canvas[cy - 1][cx - 1] = "─"
            if cell.walls & Wall.SOUTH:
                canvas[cy + 1][cx] = "─"
                canvas[cy + 1][cx + 1] = "─"
                canvas[cy + 1][cx - 1] = "─"
            if cell.walls & Wall.WEST:
                canvas[cy][cx - 2] = "│"
            if cell.walls & Wall.EAST:
                canvas[cy][cx + 2] = "│"
            if cell.is_logo:
                canvas[cy][cx] = "█"
                canvas[cy][cx + 1] = "█"
                canvas[cy][cx - 1] = "█"

    WALL_CHARS: tuple[str, ...] = (
            " ", "╵", "╶", "└",
            "╷", "│", "┌", "├",
            "╴", "┘", "─", "┴",
            "┐", "┤", "┬", "┼",
        )

    for y in range(0, render_h, 2):
        for x in range(0, render_w, 4):
            mask = 0
            if y > 0 and canvas[y - 1][x] != " ":
                mask |= Wall.NORTH
            if x + 1 < render_w and canvas[y][x + 1] != " ":
                mask |= Wall.EAST
            if y + 1 < render_h and canvas[y + 1][x] != " ":
                mask |= Wall.SOUTH
            if x > 0 and canvas[y][x - 1] != " ":
                mask |= Wall.WEST
            if (y, x) == (0, 0):
                canvas[y][x] = "╭"
            elif (y, x) == (0, render_w - 1):
                canvas[y][x] = "╮"
            elif (y, x) == (render_h - 1, 0):
                canvas[y][x] = "╰"
            elif (y, x) == (render_h - 1, render_w - 1):
                canvas[y][x] = "╯"
            else:
                canvas[y][x] = WALL_CHARS[mask]

    for line in canvas:
        print("".join(line))

    return


if __name__ == "__main__":
    renderer()
