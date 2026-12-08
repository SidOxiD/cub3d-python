import argparse
import sys
from pathlib import Path

from cub3d.errors import CubError
from cub3d.parser import parse_scene


def positive(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("ожидается положительное целое число")
    return number


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="cub3D — лабиринт от первого лица")
    parser.add_argument("scene", type=Path, metavar="файл.cub")
    parser.add_argument("--width", type=positive, default=960)
    parser.add_argument("--height", type=positive, default=600)
    parser.add_argument("--column-width", type=int, choices=(1, 2), default=1)
    args = parser.parse_args(argv)
    try:
        scene = parse_scene(args.scene)
        from cub3d.renderer import run

        run(scene, (args.width, args.height), args.column_width)
    except (CubError, OSError) as error:
        print(f"Error\n{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
