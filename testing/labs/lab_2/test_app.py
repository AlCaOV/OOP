import pytest

from app import Figure


@pytest.mark.unit
def test_triangle_type():
    assert Figure("трикутник", 4).get_figure_type == "трикутник"


@pytest.mark.unit
def test_triangle_length():
    assert Figure("трикутник", 4).get_figure_length == 4


@pytest.mark.parametrize("figure_type", Figure.FIGURES)
def test_allowed_figure(figure_type):
    assert Figure(figure_type, 1).get_figure_type == figure_type


@pytest.mark.parametrize("figure_type, angles", [("квадрат", 4), ("прямокутник", 4), ("трикутник", 3)])
def test_angles(figure_type, angles):
    assert Figure(figure_type, 1).get_angles == angles


def test_square_type(square):
    assert square.get_figure_type == "квадрат"


def test_square_length(square):
    assert square.get_figure_length == 10


def test_square_angles(square):
    assert square.get_angles == 4


@pytest.mark.parametrize("figure_type", ["коло", "ромб", "", "Квадрат", "square", None, 5])
def test_invalid_type(figure_type):
    with pytest.raises(AssertionError, match="Невідомий тип фігури"):
        Figure(figure_type, 1)


@pytest.mark.parametrize("length", [0, -1, -100, -0.5])
def test_invalid_length(length):
    with pytest.raises(AssertionError, match="Довжина має бути більшою за 0!"):
        Figure("квадрат", length)


@pytest.mark.parametrize("length", ["5", None, [1]])
def test_invalid_length_type(length):
    with pytest.raises(TypeError):
        Figure("квадрат", length)


def test_figures_count(allowed_figures):
    assert len(allowed_figures) == 3


def test_figures_have_square(allowed_figures):
    assert "квадрат" in allowed_figures
