import unittest

from poliz.entries import EntryType, PostfixEntry
from poliz.commands import Command


class TestPostfixEntry(unittest.TestCase):

    def test_variable_entry(self):
        entry = PostfixEntry(EntryType.VAR, 0)

        self.assertEqual(entry.type, EntryType.VAR)
        self.assertEqual(entry.index, 0)

    def test_constant_entry(self):
        entry = PostfixEntry(EntryType.CONST, 5)

        self.assertEqual(entry.type, EntryType.CONST)
        self.assertEqual(entry.index, 5)

    def test_command_entry(self):
        entry = PostfixEntry(
            EntryType.CMD,
            Command.ADD
        )

        self.assertEqual(entry.type, EntryType.CMD)
        self.assertEqual(entry.index, Command.ADD)

    def test_command_pointer_entry(self):
        entry = PostfixEntry(EntryType.CMD_PTR, -1)

        self.assertEqual(entry.type, EntryType.CMD_PTR)
        self.assertEqual(entry.index, -1)


if __name__ == "__main__":
    unittest.main()
