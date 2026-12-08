from dataclasses import dataclass
from math import ceil, cos, floor, hypot, radians, sin, tan

from .model import Scene, Vec

FOV = 66
PLANE = tan(radians(FOV / 2))
RADIUS = 0.2
DIRECTIONS: dict[str, Vec] = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}


@dataclass
class Player:
    x: float
    y: float
    direction: Vec

    @classmethod
    def from_scene(cls, scene: Scene) -> "Player":
        x, y = scene.start
        return cls(x + 0.5, y + 0.5, DIRECTIONS[scene.direction])

    @property
    def plane(self) -> Vec:
        dx, dy = self.direction
        return -dy * PLANE, dx * PLANE

    def rotate(self, angle: float) -> None:
        x, y = self.direction
        c, s = cos(angle), sin(angle)
        self.direction = x * c - y * s, x * s + y * c

    def move(self, scene: Scene, forward: float, strafe: float, dt: float) -> None:
        dx, dy = self.direction
        distance = 2.5 * dt / max(1.0, hypot(forward, strafe))
        vx = (dx * forward - dy * strafe) * distance
        vy = (dy * forward + dx * strafe) * distance
        # Маленькие шаги не дают перескочить стену после долгого кадра.
        steps = max(1, ceil(hypot(vx, vy) / RADIUS))
        for _ in range(steps):
            next_x = self.x + vx / steps
            if can_stand(scene, next_x, self.y):
                self.x = next_x
            next_y = self.y + vy / steps
            if can_stand(scene, self.x, next_y):
                self.y = next_y


def can_stand(scene: Scene, x: float, y: float) -> bool:
    return all(
        scene.tile(floor(px), floor(py)) == "0"
        for px in (x - RADIUS, x + RADIUS)
        for py in (y - RADIUS, y + RADIUS)
    )
