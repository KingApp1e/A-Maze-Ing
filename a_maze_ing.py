import os
import tty
import sys
import termios
from pathlib import Path
from pydantic import ValidationError
from collections.abc import Generator
from contextlib import contextmanager
from parser import MazeConfig
from generator import MazeGenerator
from renderer import MazeRenderer
from exporter import export_maze
from exceptions import MazeGenerationError


def main() -> int:
    """Run the maze application and handle execution errors."""

    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>", file=sys.stderr)
        return 2

    show_path = False
    try:
        config = MazeConfig.parse_from_file(Path(sys.argv[1]))
        maze = MazeGenerator(
                width=config.width,
                height=config.height,
                entry=config.entry,
                exit=config.exit,
                perfect=config.perfect,
                seed=config.seed,
            )
        maze.generate()
        export_maze(
            dest=config.output_file,
            grid=maze.get_grid(),
            entry=config.entry,
            exit=config.exit,
            path=maze.path,
        )
        renderer = MazeRenderer()
        with alternate_screen(), cbreak_mode():
            while True:
                clear_screen()
                renderer.render(
                    grid=maze.get_grid(),
                    entry=config.entry,
                    exit=config.exit,
                    path=maze.path if show_path else None,
                )
                print(
                    "\n1. Regenerate\t\t"
                    "2. Change color\t\t"
                    "3. Toggle path\t\t"
                    "4. Quit\n"
                )
                if not maze.has_logo:
                    msg = (
                        "Warning: Not enough space to display the 42 logo!"
                    )
                    if sys.stdout.isatty():
                        print(f"\033[93m{msg}\033[0m")
                    else:
                        print(msg)
                print(
                    "\nPlease select an option! (1-4)", end="", flush=True
                )
                choice = read_key()
                if choice in ("", "4", "\x04"):
                    break
                if choice == "1":
                    maze.generate()
                elif choice == "2":
                    renderer.next_color()
                elif choice == "3":
                    show_path = not show_path

    except ValidationError as e:
        for err in e.errors():
            msg = err["msg"]
            original = err.get("ctx", {}).get("error")

            if err["type"] == "value_error":
                if isinstance(original, ValueError):
                    msg = str(original)
            field = ".".join(str(part).upper() for part in err["loc"])
            if field:
                print(f"Error [{field}]: {msg}", file=sys.stderr)
            else:
                print(f"Error: {msg}", file=sys.stderr)
        return 1

    except (OSError, ValueError, MazeGenerationError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    except KeyboardInterrupt:
        print("\nInterrupted by user.", file=sys.stderr)
        return 130

    return 0


@contextmanager
def alternate_screen() -> Generator[None, None, None]:
    """Preserve and restore the original terminal screen."""

    if not sys.stdout.isatty():
        yield
        return

    try:
        print("\033[?1049h\033[?25l", end="", flush=True)
        yield
    finally:
        print("\033[?1049l\033[?25h", end="", flush=True)


@contextmanager
def cbreak_mode() -> Generator[None, None, None]:
    """Disable line buffering and input echo on stdin."""

    if not sys.stdin.isatty():
        yield
        return

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        yield
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


def read_key() -> str:
    """Read a single character from stdin without Enter."""

    if sys.stdin.isatty():
        data = os.read(sys.stdin.fileno(), 1)
        return data.decode("utf-8", errors="ignore")

    return sys.stdin.read(1)


def clear_screen() -> None:
    """Clear the current terminal screen when stdout is a TTY."""

    if sys.stdout.isatty():
        print("\033[2J\033[H", end="", flush=True)


if __name__ == "__main__":
    sys.exit(main())
