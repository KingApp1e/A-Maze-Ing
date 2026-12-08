import sys
from pathlib import Path
from pydantic import ValidationError
from parser import ConfigData
from generator import MazeGenerator, MazeSizeError


def main() -> int:
    if len(sys.argv) != 2:
        print("You have to provide a file!", file=sys.stderr)
        return 2

    filepath = Path(sys.argv[1])
    try:
        config = ConfigData.from_file(filepath)

        while True:
            maze = MazeGenerator(
                width=config.width,
                height=config.height,
                entry=config.entry,
                exit=config.exit,
                perfect=config.perfect,
                seed=config.seed
            )
            maze.generate()

    except ValidationError as e:
        for err in e.errors():
            msg = err["msg"].removeprefix("Value error, ")
            if err["loc"]:
                field = str(err["loc"][0]).upper()
                print(f"Error [{field}]: {msg}", file=sys.stderr)
            else:
                print(f"Error: {msg}", file=sys.stderr)
        return 1

    except (OSError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    except MazeSizeError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    main()
