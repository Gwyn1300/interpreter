import unittest

from poliz.constants import ConstantTable


class TestConstantTable(unittest.TestCase):

    def setUp(self):
        self.table = ConstantTable()

    def test_add_constant(self):
        index = self.table.add(10)

        self.assertEqual(index, 0)
        self.assertEqual(self.table.get(index), 10)

    def test_add_multiple_constants(self):
        first = self.table.add(10)
        second = self.table.add(20)

        self.assertEqual(first, 0)
        self.assertEqual(second, 1)

    def test_duplicate_constant(self):
        first = self.table.add(10)
        second = self.table.add(10)

        self.assertEqual(first, second)
        self.assertEqual(len(self.table), 1)

    def test_different_types(self):
        integer = self.table.add(10)
        floating = self.table.add(10.0)

        self.assertNotEqual(integer, floating)


if __name__ == "__main__":
    unittest.main()
