
import unittest

from poliz.generator import PolizGenerator
from poliz.entries import EntryType
from poliz.commands import Command


class TestPolizGenerator(unittest.TestCase):

    def setUp(self):
        self.generator = PolizGenerator()

    def test_write_cmd(self):
        self.generator.write_cmd(Command.ADD)

        entry = self.generator.entries[0]

        self.assertEqual(entry.type, EntryType.CMD)
        self.assertEqual(entry.index, Command.ADD)

    def test_write_var(self):
        self.generator.write_var(3)

        entry = self.generator.entries[0]

        self.assertEqual(entry.type, EntryType.VAR)
        self.assertEqual(entry.index, 3)

    def test_write_const(self):
        self.generator.write_const(5)

        entry = self.generator.entries[0]

        self.assertEqual(entry.type, EntryType.CONST)
        self.assertEqual(entry.index, 5)

    def test_write_cmd_ptr(self):
        index = self.generator.write_cmd_ptr(-1)

        self.assertEqual(index, 0)
        self.assertEqual(
            self.generator.entries[0].type,
            EntryType.CMD_PTR
        )

    def test_set_cmd_ptr(self):
        index = self.generator.write_cmd_ptr(-1)

        self.generator.set_cmd_ptr(index, 10)

        self.assertEqual(
            self.generator.entries[index].index,
            10
        )

    def test_set_invalid_pointer(self):
        with self.assertRaises(IndexError):
            self.generator.set_cmd_ptr(0, 10)

    def test_set_non_pointer(self):
        self.generator.write_cmd(Command.ADD)

        with self.assertRaises(ValueError):
            self.generator.set_cmd_ptr(0, 10)

    def test_position(self):
        self.generator.write_var(0)
        self.generator.write_const(1)
        self.generator.write_cmd(Command.ADD)

        self.assertEqual(self.generator.position, 3)


if __name__ == "__main__":
    unittest.main()
