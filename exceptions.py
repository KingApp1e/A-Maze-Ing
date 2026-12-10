class MazeSizeError(ValueError):
    """Indicate invalid dimensions for the requested maze mode."""


class MazeGenerationError(RuntimeError):
    """Indicate a failure during maze generation."""


class LogoOverlapError(ValueError):
    """Indicate an invalid coordinate placement regarding the logo."""


class LogoSizeWarning(UserWarning):
    """Indicate insufficient space for the 42 logo."""
