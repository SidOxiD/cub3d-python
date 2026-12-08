from math import pi

import pytest

from cub3d.errors import CubError
from cub3d.model import Scene, Vec
from cub3d.parser import parse_scene
from cub3d.player import Player
from cub3d.raycast import camera_x, cast_ray, ray_direction, texture_x, wall_span


@pytest.fixture
def room() -> Scene:
    return Scene(
        ("11111", "10001", "10001", "10001", "11111"), {}, (0, 0, 0), (0, 0, 0), (2, 2), "N"
    )


@pytest.mark.parametrize(
    ("letter", "ray", "side", "facing"),
    [
        ("N", (0, -1), 1, "NO"),
        ("S", (0, 1), 1, "SO"),
        ("W", (-1, 0), 0, "WE"),
        ("E", (1, 0), 0, "EA"),
    ],
)
def test_cardinal_rays(room: Scene, letter: str, ray: Vec, side: int, facing: str) -> None:
    scene = Scene(room.grid, {}, room.floor, room.ceiling, room.start, letter)
    player = Player.from_scene(scene)
    assert player.direction == ray
    assert sum(a * b for a, b in zip(player.direction, player.plane)) == pytest.approx(0)
    hit = cast_ray(room, (2.5, 2.5), ray)
    assert (hit.distance, hit.side, hit.facing, hit.wall_x) == (1.5, side, facing, 0.5)


def test_rotation(room: Scene) -> None:
    player = Player.from_scene(room)
    player.rotate(pi / 2)
    assert player.direction == pytest.approx((1, 0))
    plane = player.plane
    player.rotate(2 * pi)
    assert player.direction == pytest.approx((1, 0))
    assert player.plane == pytest.approx(plane)


def test_forward_and_strafe(room: Scene) -> None:
    player = Player.from_scene(room)
    player.move(room, 1, 0, 0.2)
    player.move(room, 0, 1, 0.2)
    assert (player.x, player.y) == pytest.approx((3, 2))


def test_collision_and_slide(room: Scene) -> None:
    player = Player(3.75, 2.5, (1, 0))
    player.move(room, 1, 1, 0.3)
    assert player.x == 3.75
    assert player.y > 3


def test_frame_time(room: Scene) -> None:
    slow = Player.from_scene(room)
    fast = Player.from_scene(room)
    slow.move(room, 1, 0, 0.2)
    for _ in range(10):
        fast.move(room, 1, 0, 0.02)
    assert slow.y == pytest.approx(fast.y)


def test_flat_wall_and_offset(room: Scene) -> None:
    assert camera_x(480, 960) == 0
    direction = (0, -1)
    ray = ray_direction(direction, (0.65, 0), -0.5)
    hit = cast_ray(room, (2.5, 2.5), ray)
    assert hit.distance == pytest.approx(cast_ray(room, (2.5, 2.5), direction).distance)
    assert hit.wall_x == pytest.approx(0.0125)


def test_projection_and_flip() -> None:
    assert wall_span(600, 2) == (150, 450)
    assert wall_span(600, 0.5) == (-300, 900)
    assert texture_x(0.25, "NO", 64) == 16
    assert texture_x(0.25, "WE", 64) == 47
    assert texture_x(0.25, "SO", 64) == 47


def test_open_ray_fails() -> None:
    scene = Scene(("000", "000", "000"), {}, (0, 0, 0), (0, 0, 0), (1, 1), "N")
    with pytest.raises(CubError, match="вышел"):
        cast_ray(scene, (1.5, 1.5), (1, 0))


def test_headless_frame(room: Scene) -> None:
    from cub3d.renderer import Renderer, pygame

    scene = Scene(
        room.grid, parse_scene("maps/simple.cub").textures, (1, 2, 3), (4, 5, 6), room.start, "N"
    )
    surface = pygame.Surface((96, 60))
    renderer = Renderer(scene, surface.get_size())
    renderer.render(surface, Player.from_scene(scene))
    assert tuple(surface.get_at((48, 9)))[:3] == scene.ceiling
    texture = pygame.image.load(scene.textures["NO"])
    assert surface.get_at((48, 10)) == texture.get_at((32, 0))
    assert tuple(surface.get_at((48, 49)))[:3] != scene.floor
    assert tuple(surface.get_at((48, 50)))[:3] == scene.floor
