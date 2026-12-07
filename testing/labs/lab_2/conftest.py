import pytest

from app import Figure


@pytest.fixture
def length():
    return 10


@pytest.fixture
def square(length):
    return Figure("квадрат", length)


@pytest.fixture(scope="module")
def allowed_figures():
    print("створюю список фігур")
    return Figure.FIGURES
