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


class ConfigData(BaseModel):
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    entry: tuple[int, int]
    outry: tuple[int, int] = Field(validation_alias="exit")
    output_file: Path
    perfect: bool
    seed: int | None = None

    @field_validator("entry", "outry", mode="before")
    @classmethod
    def parse_tuples(cls, value: object) -> object:
        if isinstance(value, str):
            split: list[str] = value.split(",")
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
                    (f"{point} ({x},{y}) is out of bounds, buddy!")
                )
        # TODO: 42 logo checker for entry, outry

        return self

    def get_config(filepath: Path) -> dict[str, str]:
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
                key, value = line.split("=", maxsplit=1)
                if not key.strip() or not value.strip():
                    raise ValueError(f"Line {line_num}: key or value is empty!")
                if key.strip().lower() in config:
                    raise ValueError(f"{key} has been provided twice!")
                config[key.strip().lower()] = value.strip()

        return config


def parser() -> None:
    if len(sys.argv) != 2:
        print("You have to provide a file!")
        return

    filepath = Path(sys.argv[1])

    try:
        maze_data = ConfigData.model_validate(ConfigData.get_config(filepath))
    except ValidationError as e:
        for err in e.errors():
            msg = err["msg"].removeprefix("Value error, ")
            if err["loc"]:
                field = str(err["loc"][0]).upper()
                print(f"Error [{field}]: {msg}")
            else:
                print(f"Error: {msg}")
        return
    except (OSError, UnicodeDecodeError, ValueError) as e:
        print(f"Error: {e}")
        return

    print(maze_data)
    return


if __name__ == "__main__":
    parser()
