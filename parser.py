import sys
from pathlib import Path
from typing import Self

from pydantic import (
    BaseModel,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)

class TheMaze(BaseModel):
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    entry: tuple[int, int]
    outry: tuple[int, int]
    output_file: Path
    perfect: bool


    @field_validator("entry", "outry", mode="before")
    @classmethod
    def parse_tuples(cls, value: object) -> object:
        if isinstance(value, str):
            split = value.split(",")
            if len(split) != 2:
                raise ValueError("Coordinates must be in 'x,y' form")
            return (split[0].strip(), split[1].strip())
        return value

    @model_validator(mode="after")
    def reason_to_exist(self) -> Self:
        if self.entry == self.outry:
            raise ValueError("Entry and Outry mustn't overlap!")

        for point, (x, y) in [("ENTRY", self.entry), ("EXIT", self.outry)]:
            if not (0 <= x < self.width and 0 <= y < self.height):
                raise ValueError(
                    f("{point} ({x},{y}) is out of bounds, buddy!")
                )

        return self


def parse(filepath: Path) -> TheMaze:
    if not filepath.is_file():
        raise FileNotFoundError(f"{filepath} is no file.")

    config: dict[str, str] = {}
    with filepath.open(mode="r", encoding="utf-8") as file:
        for line_num, raw_line in enumerate(file, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                raise ValueError(f"Line {line_num}: misses the '='!")

            key, value = line.split("=")
            config[key.lower()] = value

    return TheMaze(**config)


def main() -> int:
    if len(sys.argv) == 2:
        filepath = Path(sys.argv[1])

        try:
            maze_data = parse(filepath)
        except (OSError, UnicodeDecodeError, ValueError, ValidationError) as e:
            print (f"Error: {e}", file=sys.stderr)
            return 1

    else:
        print("You have to provide a file!", file=sys.stderr)
        return 1

    print(config)
    return 0


if __name__ == "__main__":
    sys.exit(main())
