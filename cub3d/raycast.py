from dataclasses import dataclass
from math import floor, inf

from .errors import CubError
from .model import Scene, Vec


@dataclass(frozen=True)
class Hit:
    distance: float
    side: int
    facing: str
    wall_x: float


def camera_x(x: int, width: int) -> float:
    return 2 * x / width - 1


def ray_direction(direction: Vec, plane: Vec, cam_x: float) -> Vec:
    return direction[0] + plane[0] * cam_x, direction[1] + plane[1] * cam_x


def wall_facing(side: int, ray: Vec) -> str:
    if side == 0:
        return "EA" if ray[0] > 0 else "WE"
    return "SO" if ray[1] > 0 else "NO"


def cast_ray(scene: Scene, position: Vec, ray: Vec) -> Hit:
    px, py = position
    rx, ry = ray
    x, y = floor(px), floor(py)
    if (rx, ry) == (0, 0):
        raise CubError("нулевой вектор луча")
    dx = abs(1 / rx) if rx else inf
    dy = abs(1 / ry) if ry else inf
    step_x = -1 if rx < 0 else 1
    step_y = -1 if ry < 0 else 1
    next_x = (px - x if rx < 0 else x + 1 - px) * dx
    next_y = (py - y if ry < 0 else y + 1 - py) * dy

    for _ in range(2 * (scene.width + scene.height)):
        if next_x < next_y:
            x += step_x
            distance, side = next_x, 0
            next_x += dx
        else:
            y += step_y
            distance, side = next_y, 1
            next_y += dy
        tile = scene.tile(x, y)
        if tile == "1":
            along = py + distance * ry if side == 0 else px + distance * rx
            return Hit(distance, side, wall_facing(side, ray), along - floor(along))
        if tile == " ":
            break
    raise CubError("луч вышел за пределы замкнутой карты")


def wall_span(height: int, distance: float) -> tuple[int, int]:
    size = max(1, round(height / max(distance, 1e-6)))
    top = (height - size) // 2
    return top, top + size


def texture_x(wall_x: float, facing: str, width: int) -> int:
    column = min(width - 1, int(wall_x * width))
    return width - 1 - column if facing in {"SO", "WE"} else column
