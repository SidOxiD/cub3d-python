import argparse
import platform
from pathlib import Path

from cub3d.parser import parse_scene
from cub3d.renderer import benchmark


def main() -> None:
    parser = argparse.ArgumentParser(description="Замер отрисовки при 960×600")
    parser.add_argument("--frames", type=int, default=300)
    parser.add_argument("--window", action="store_true", help="включить вывод кадра в окно")
    args = parser.parse_args()
    if args.frames < 1:
        parser.error("--frames должен быть положительным")
    elapsed = benchmark(parse_scene(Path("maps/maze.cub")), args.frames, args.window)
    print(f"{platform.system()} | Python {platform.python_version()}")
    print(f"960x600 width 1 | {args.frames} frames")
    print(f"{1000 * elapsed / args.frames:.2f} ms/frame | {args.frames / elapsed:.2f} FPS")


if __name__ == "__main__":
    main()
