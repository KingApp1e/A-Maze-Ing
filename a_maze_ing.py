import sys
import warnings
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from pydantic import ValidationError
from exceptions import MazeGenerationError
from parser import MazeConfig
from generator import MazeGenerator
from renderer import MazeRenderer
from exporter import export_maze


def main() -> int:
    """Run the maze application and handle execution errors."""

    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>", file=sys.stderr)
        return 2

    show_path = False
    configpath = Path(sys.argv[1])
    warnings.formatwarning = format_warning
    session_warnings: list[warnings.WarningMessage] = []
    try:
        config = MazeConfig.parse_from_file(configpath)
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
            filepath=Path("maze.txt"),
            grid=maze.get_grid(),
            entry=config.entry,
            exit=config.exit,
            path=maze.get_path(),
        )
        renderer = MazeRenderer()
        with warnings.catch_warnings(record=True) as session_warnings:
            with alternate_screen():
                while True:
                    clear_screen()
                    renderer.render(
                        grid=maze.get_grid(),
                        entry=config.entry,
                        exit=config.exit,
                        path=maze.get_path() if show_path else None,
                    )
                    print(
                        "\n1. Regenerate\t\t"
                        "2. Change color\t\t"
                        "3. Toggle path\t\t"
                        "4. Quit\n"
                    )
                    try:
                        choice = input("Select option: ").strip()
                    except EOFError:
                        break
                    if choice == "1":
                        maze.generate()
                    elif choice == "2":
                        renderer.next_color()
                    elif choice == "3":
                        show_path = not show_path
                    elif choice == "4":
                        break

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

    finally:
        for warning in session_warnings:
            print(f"Warning: {warning.message}", file=sys.stderr)

    return 0


def format_warning(
    message: Warning | str,
    category: type[Warning],
    filename: str,
    lineno: int,
    line: str | None = None,
) -> str:
    """Format warnings as concise user-facing messages."""

    return f"Warning: {message}\n"


@contextmanager
def alternate_screen() -> Generator[None, None, None]:
    """Preserve and restore the original terminal screen."""
    if not sys.stdout.isatty():
        yield
        return

    try:
        print("\033[?1049h", end="", flush=True)
        yield
    finally:
        print("\033[?1049l", end="", flush=True)


def clear_screen() -> None:
    """Clear the current terminal screen when stdout is a TTY."""

    if sys.stdout.isatty():
        print("\033[2J\033[H", end="", flush=True)


if __name__ == "__main__":
    sys.exit(main())
