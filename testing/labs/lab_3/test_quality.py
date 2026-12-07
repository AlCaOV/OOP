from app import Figure


def test_without_check():
    Figure("трикутник", 1).get_angles


def test_with_check():
    assert Figure("трикутник", 1).get_angles == 3
