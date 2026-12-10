import sys
import warnings
from pathlib import Path
from pydantic import ValidationError
from exceptions import MazeGenerationError
from parser import MazeConfig
from generator import MazeGenerator
from renderer import MazeRenderer


def main() -> int:
    """Run the maze application and handle execution errors."""

    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>", file=sys.stderr)
        return 2

    filepath = Path(sys.argv[1])
    show_path = False
    warnings.formatwarning = format_warning
    print("\033[?1049h", end="", flush=True)
    try:
        config = MazeConfig.parse_from_file(filepath)
        maze = MazeGenerator(
                width=config.width,
                height=config.height,
                entry=config.entry,
                exit=config.exit,
                perfect=config.perfect,
                seed=config.seed,
            )
        maze.generate()
        while True:

            # MazeExporter.export(maze.get_path())
            clear_screen()
            MazeRenderer().render(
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
            except (EOFError, KeyboardInterrupt):
                break
            if choice == "1":
                maze.generate()
            elif choice == "2":
                MazeRenderer().next_color()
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

    finally:
        print("\033[?1049l", end="", flush=True)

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


def clear_screen() -> None:
    """Clear the terminal screen and reset the cursor position."""

    print("\033[2J\033[H", end="", flush=True)


if __name__ == "__main__":
    sys.exit(main())
