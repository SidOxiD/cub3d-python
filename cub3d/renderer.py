import os
from pathlib import Path
from time import perf_counter

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame  # noqa: E402

from .errors import CubError
from .model import Scene
from .player import Player
from .raycast import camera_x, cast_ray, ray_direction, texture_x, wall_span


def load_columns(path: Path) -> list[pygame.Surface]:
    try:
        # Blit быстрее, если формат пикселей совпадает с форматом целевой поверхности.
        loaded = pygame.image.load(path)
        image = pygame.Surface(loaded.get_size(), depth=32)
        image.blit(loaded, (0, 0))
    except (pygame.error, OSError) as error:
        raise CubError(f"не удалось загрузить текстуру {path}: {error}") from error
    if image.get_width() != image.get_height():
        raise CubError(f"текстура должна быть квадратной: {path}")
    return [image.subsurface((x, 0, 1, image.get_height())) for x in range(image.get_width())]


class Renderer:
    def __init__(self, scene: Scene, size: tuple[int, int], column_width: int = 1) -> None:
        self.scene = scene
        self.textures = {key: load_columns(path) for key, path in scene.textures.items()}
        self.width, self.height = size
        self.columns = [
            (x, min(column_width, self.width - x), camera_x(x, self.width))
            for x in range(0, self.width, column_width)
        ]

    def render(self, surface: pygame.Surface, player: Player) -> None:
        surface.fill(self.scene.ceiling)
        surface.fill(self.scene.floor, (0, self.height // 2, self.width, self.height))
        position = player.x, player.y
        plane = player.plane
        for x, width, cam in self.columns:
            hit = cast_ray(self.scene, position, ray_direction(player.direction, plane, cam))
            top, bottom = wall_span(self.height, hit.distance)
            texture = self.textures[hit.facing]
            source = texture[texture_x(hit.wall_x, hit.facing, len(texture))]
            draw_top, draw_bottom = max(0, top), min(bottom, self.height)
            full_height = bottom - top
            if full_height > self.height:
                source_height = source.get_height()
                first = (draw_top - top) * source_height // full_height
                last = ((draw_bottom - top) * source_height + full_height - 1) // full_height
                source = source.subsurface((0, first, 1, last - first))
            strip = pygame.transform.scale(source, (width, draw_bottom - draw_top))
            surface.blit(strip, (x, draw_top))


def run(scene: Scene, size: tuple[int, int], column_width: int) -> None:
    try:
        surface = pygame.display.set_mode(size)
        renderer = Renderer(scene, size, column_width)
        player = Player.from_scene(scene)
        clock = pygame.time.Clock()
        caption_time = 0.0
        while True:
            dt = clock.tick(144) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
                ):
                    return
            keys = pygame.key.get_pressed()
            player.rotate((int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])) * 1.8 * dt)
            player.move(
                scene,
                int(keys[pygame.K_w]) - int(keys[pygame.K_s]),
                int(keys[pygame.K_d]) - int(keys[pygame.K_a]),
                dt,
            )
            renderer.render(surface, player)
            pygame.display.flip()
            caption_time += dt
            if caption_time >= 0.25:
                pygame.display.set_caption(f"cub3D | {clock.get_fps():.0f} FPS")
                caption_time = 0.0
    except pygame.error as error:
        raise CubError(str(error)) from error
    finally:
        pygame.display.quit()


def capture(scene: Scene, path: Path) -> None:
    size = (960, 600)
    surface = pygame.Surface(size)
    Renderer(scene, size).render(surface, Player.from_scene(scene))
    pygame.image.save(surface, path)


def benchmark(scene: Scene, frames: int, window: bool = False) -> float:
    size = (960, 600)
    try:
        surface = pygame.display.set_mode(size) if window else pygame.Surface(size)
        renderer = Renderer(scene, size, column_width=1)
        player = Player.from_scene(scene)
        for frame in range(30 + frames):
            if frame == 30:
                start = perf_counter()
            renderer.render(surface, player)
            if window:
                pygame.event.pump()
                pygame.display.flip()
        return perf_counter() - start
    finally:
        if window:
            pygame.display.quit()
