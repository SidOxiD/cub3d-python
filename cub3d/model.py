from dataclasses import dataclass
from pathlib import Path

Color = tuple[int, int, int]
Vec = tuple[float, float]
Cell = tuple[int, int]


@dataclass(frozen=True)
class Scene:
    grid: tuple[str, ...]
    textures: dict[str, Path]
    floor: Color
    ceiling: Color
    start: Cell
    direction: str

    @property
    def width(self) -> int:
        return len(self.grid[0])

    @property
    def height(self) -> int:
        return len(self.grid)

    def tile(self, x: int, y: int) -> str:
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x]
        return " "
