class CubError(Exception):
    """Ошибка приложения, которую можно показать пользователю."""


class SceneFormatError(CubError):
    """Некорректное описание сцены."""
