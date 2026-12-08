from pathlib import Path

from .errors import SceneFormatError
from .model import Cell, Color, Scene

REQUIRED = {"NO", "SO", "WE", "EA", "F", "C"}
WALLS = {"NO", "SO", "WE", "EA"}
STARTS = "NSEW"


def parse_color(value: str, line: int = 0) -> Color:
    prefix = f"строка {line}: " if line else ""
    parts = [part.strip(" \t") for part in value.split(",")]
    if len(parts) != 3 or any(
        not part.isascii() or not part.isdecimal() or len(part) > 3 for part in parts
    ):
        raise SceneFormatError(prefix + "цвет должен содержать три целых числа RGB")
    red, green, blue = map(int, parts)
    if max(red, green, blue) > 255:
        raise SceneFormatError(prefix + "компоненты RGB должны быть в диапазоне 0–255")
    return red, green, blue


def texture_path(value: str, parent: Path, line: int) -> Path:
    path = Path(value)
    if path.suffix.lower() != ".png":
        raise SceneFormatError(f"строка {line}: ожидается текстура PNG")
    for candidate in (path, parent / path):
        if candidate.is_file():
            return candidate.resolve()
    raise SceneFormatError(f"строка {line}: текстура не найдена: {value}")


def parse_map(rows: list[str], first: int) -> tuple[tuple[str, ...], Cell, str]:
    if not rows:
        raise SceneFormatError("карта отсутствует")
    width = max(map(len, rows))
    grid = [row.ljust(width) for row in rows]
    start: Cell | None = None
    direction = ""
    for y, row in enumerate(grid):
        if not rows[y]:
            raise SceneFormatError(f"строка {first + y}: пустая строка внутри карты")
        for x, tile in enumerate(row):
            location = f"строка {first + y}, колонка {x + 1}"
            if tile not in " 10" + STARTS:
                raise SceneFormatError(f"{location}: недопустимый символ {tile!r} в карте")
            if tile in STARTS:
                if start is not None:
                    raise SceneFormatError(f"{location}: второй игрок")
                start, direction = (x, y), tile
            if tile in "0" + STARTS:
                for ny in range(y - 1, y + 2):
                    for nx in range(x - 1, x + 2):
                        if not (0 <= ny < len(grid) and 0 <= nx < width) or grid[ny][nx] == " ":
                            raise SceneFormatError(f"{location}: карта не замкнута")
    if start is None:
        raise SceneFormatError("на карте отсутствует игрок")
    x, y = start
    grid[y] = grid[y][:x] + "0" + grid[y][x + 1 :]
    return tuple(grid), start, direction


def parse_scene(filename: str | Path) -> Scene:
    path = Path(filename)
    if path.suffix != ".cub":
        raise SceneFormatError("ожидается файл с расширением .cub")
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeError as error:
        raise SceneFormatError("файл сцены должен быть в UTF-8") from error
    elements: dict[str, tuple[str, int]] = {}
    index = 0
    for index, row in enumerate(lines):
        if not row.strip():
            continue
        parts = row.split(maxsplit=1)
        key = parts[0]
        if key not in REQUIRED:
            break
        if key in elements or len(parts) != 2:
            raise SceneFormatError(f"строка {index + 1}: повтор или пустое значение {key}")
        elements[key] = parts[1].strip(), index + 1
    else:
        index = len(lines)
    missing = REQUIRED - elements.keys()
    if missing:
        raise SceneFormatError(
            f"строка {index + 1}: отсутствуют элементы {', '.join(sorted(missing))}"
        )
    rows = lines[index:]
    while rows and not rows[-1].strip():
        rows.pop()
    textures = {key: texture_path(elements[key][0], path.parent, elements[key][1]) for key in WALLS}
    floor = parse_color(*elements["F"])
    ceiling = parse_color(*elements["C"])
    grid, start, direction = parse_map(rows, index + 1)
    return Scene(grid, textures, floor, ceiling, start, direction)
