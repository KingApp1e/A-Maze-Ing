from pathlib import Path
from typing_extensions import Self
from datatypes import Coord
from validator import validate_parameters
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class MazeConfig(BaseModel):
    """Load, validate, and store maze configuration parameters."""

    width: int = Field(gt=0)
    height: int = Field(gt=0)
    entry: Coord
    exit: Coord
    output_file: Path
    perfect: bool
    seed: int | None = None
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )

    @classmethod
    def parse_from_file(cls, filepath: Path) -> Self:
        """Load and validate a configuration file."""

        return cls.model_validate(cls._get_config(filepath))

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
    def _validate_parameters(self) -> Self:
        """Apply maze parameter validation."""

        validate_parameters(
            self.width,
            self.height,
            self.entry,
            self.exit,
            self.perfect,
        )

        return self

    @staticmethod
    def _get_config(filepath: Path) -> dict[str, str]:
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
