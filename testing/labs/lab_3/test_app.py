import pytest

from app import Figure


@pytest.mark.parametrize("figure_type, angles", [("квадрат", 4), ("прямокутник", 4), ("трикутник", 3)])
def test_angles(figure_type, angles):
    assert Figure(figure_type, 1).get_angles == angles


def test_unknown_type():
    figure = Figure("квадрат", 1)
    figure.type = "коло"
    assert figure.get_angles == 0


def test_invalid_length():
    with pytest.raises(AssertionError):
        Figure("квадрат", 0)


def test_invalid_type():
    with pytest.raises(AssertionError):
        Figure("коло", 1)
