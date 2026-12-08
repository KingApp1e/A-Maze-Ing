from pathlib import Path
from typing import Self
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class ConfigData(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )

    width: int = Field(gt=0)
    height: int = Field(gt=0)
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: Path
    perfect: bool
    seed: int | None = None

    @field_validator("entry", "exit", mode="before")
    @classmethod
    def _parse_tuples(cls, value: object) -> object:
        """Convert comma-separated coordinate strings into tuples."""
        if isinstance(value, str):
            parts: list[str] = value.split(",")
            if len(parts) != 2:
                raise ValueError("Coordinates must be in 'x,y' form")
            return (parts[0].strip(), parts[1].strip())
        return value

    @model_validator(mode="after")
    def _validate_coordinates(self) -> Self:
        """Validate the entry and exit coordinates of the maze."""
        if self.entry == self.exit:
            raise ValueError("Entry and Exit mustn't overlap!")

        for point, (x, y) in [("ENTRY", self.entry), ("EXIT", self.exit)]:
            if not (0 <= x < self.width and 0 <= y < self.height):
                raise ValueError(
                    f"{point} ({x},{y}) is out of bounds!"
                )
        return self

    @model_validator(mode="after")
    def _validate_size(self) -> Self:
        """Ensure the dimensions support the requested maze mode."""
        if self.width * self.height < 2:
            raise ValueError("Maze must contain at least two cells!")

        if not self.perfect:
            max_cycles = (self.width - 1) * (self.height - 1)
            if max_cycles < 2:
                raise ValueError(
                    "Maze is too small for non-perfect generation!"
                )
        return self

    @staticmethod
    def get_config(filepath: Path) -> dict[str, str]:
        """Parse a configuration file into a dictionary."""
        config: dict[str, str] = {}

        with filepath.open(mode="r", encoding="utf-8") as file:
            for line_num, raw_line in enumerate(file, start=1):
                line = raw_line.strip()

                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    raise ValueError(f"Line {line_num}: Missing '='!")
                key, value = line.split("=", maxsplit=1)
                key = key.strip().lower()
                value = value.strip()
                if not key or not value:
                    raise ValueError(
                        f"Line {line_num}: Key or value is empty!"
                    )
                if key in config:
                    raise ValueError(
                        f"Line {line_num}: {key} has been provided twice!"
                    )
                config[key] = value
        return config

    @classmethod
    def from_file(cls, filepath: Path) -> Self:
        """Load and validate a configuration file."""
        return cls.model_validate(cls.get_config(filepath))
