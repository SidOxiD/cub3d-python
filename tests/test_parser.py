from pathlib import Path

import pytest

from cub3d.errors import SceneFormatError
from cub3d.parser import parse_color, parse_scene
from main import main


def test_simple_scene() -> None:
    scene = parse_scene("maps/simple.cub")
    assert (scene.width, scene.height) == (10, 8)
    assert (scene.start, scene.direction) == ((4, 3), "N")
    assert scene.tile(4, 3) == "0"
    assert (scene.floor, scene.ceiling) == ((40, 43, 47), (24, 30, 39))
    assert scene.textures["NO"].name == "north.png"


def test_reordered_headers_and_relative_paths(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    lines = Path("maps/simple.cub").read_text().splitlines()
    for path in Path("textures").glob("*.png"):
        (tmp_path / path.name).write_bytes(path.read_bytes())
    filename = tmp_path / "test.cub"
    text = "\n\n".join(reversed([line.replace("textures/", "") for line in lines[:7] if line]))
    filename.write_text(text + "\n\n" + "\n".join(lines[8:]) + "\n\n")
    monkeypatch.chdir(tmp_path.parent)
    assert parse_scene(filename).textures["NO"] == tmp_path / "north.png"


def test_irregular() -> None:
    scene = parse_scene("maps/irregular.cub")
    assert scene.grid[0] == "111111   "


@pytest.mark.parametrize(
    ("name", "message"),
    [
        ("open_edge", "строка 10, колонка 3: карта не замкнута"),
        ("open_space", "строка 10, колонка 3: карта не замкнута"),
        ("invalid_tile", "строка 11, колонка 2: недопустимый символ"),
        ("two_players", "строка 10, колонка 3: второй игрок"),
        ("no_player", "на карте отсутствует игрок"),
        ("blank_line", "строка 12: пустая строка"),
        ("bad_color", "строка 6: компоненты RGB"),
        ("missing_texture", "строка 1: текстура не найдена"),
        ("duplicate", "строка 7: повтор"),
        ("missing_element", "строка 8: отсутствуют элементы SO"),
    ],
)
def test_invalid_maps(name: str, message: str, capsys: pytest.CaptureFixture[str]) -> None:
    filename = f"maps/bad/{name}.cub"
    with pytest.raises(SceneFormatError) as failure:
        parse_scene(filename)
    assert message in str(failure.value)
    assert main([filename]) == 1
    assert capsys.readouterr().err.startswith("Error\n" + message)


@pytest.mark.parametrize("value", ["-1,2,3", "1,2", "1,2,3,4", "256,0,0", "1.5,2,3"])
def test_invalid_color(value: str) -> None:
    with pytest.raises(SceneFormatError):
        parse_color(value)


def test_color_whitespace() -> None:
    assert parse_color(" 0, 100 ,255 ") == (0, 100, 255)


def test_cli_arguments() -> None:
    with pytest.raises(SystemExit) as failure:
        main([])
    assert failure.value.code == 2


def test_missing_scene(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["does-not-exist.cub"]) == 1
    assert capsys.readouterr().err.startswith("Error\n")
