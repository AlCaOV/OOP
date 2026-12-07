import unittest

from app import Figure


class TestFigure(unittest.TestCase):
    def test_square(self):
        self.assertEqual(4, Figure("квадрат", 1).get_angles)

    def test_rectangle(self):
        self.assertEqual(4, Figure("прямокутник", 1).get_angles)

    def test_triangle(self):
        self.assertEqual(3, Figure("трикутник", 1).get_angles)


if __name__ == "__main__":
    unittest.main()
