import argparse
from pathlib import Path

from cub3d.parser import parse_scene
from cub3d.renderer import capture


def main() -> None:
    parser = argparse.ArgumentParser(description="Сохранить кадр сцены в PNG")
    parser.add_argument("scene", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    capture(parse_scene(args.scene), args.output)


if __name__ == "__main__":
    main()
