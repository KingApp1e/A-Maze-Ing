from parser import ConfigData, parser

class Cell:
    def __init__(
            self,
            logo: bool,
            x: int,
            y: int,
            ):
        self.__x: int = x
        self.__y: int = y
        self.__logo: bool = logo
        left: bool = True
        up: bool = True
        right: bool = True
        down: bool = True
        visited: bool = False

    def make_cells(width, height) -> None:
        for x in width:
            for y in height:
                if check_logo(width, height, x, y):
                    cell = Cell(self, True, x, y)
                else:
                    cell = Cell(self, False, x, y)

    def check_logo(width, height, x, y) -> bool:


class Maze:
    def __init__(
            self,
            config_data: ConfigData,
            ):
        map: tuple[config_data.width, config_data.height]



