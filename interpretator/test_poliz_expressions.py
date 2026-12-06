import unittest

from parser.parser import Parser
from poliz.generator import PolizGenerator
from poliz.constants import ConstantTable
from poliz.entries import EntryType
from poliz.commands import Command
from identifiers.identifier_table import (
    IdentifierTable,
    Identifier
)


class TestPolizExpressions(unittest.TestCase):

    def setUp(self):
        self.identifiers = IdentifierTable()
        self.constants = ConstantTable()
        self.poliz = PolizGenerator()

        self.identifiers.insert(
            Identifier("a", "int")
        )
        self.identifiers.insert(
            Identifier("b", "int")
        )

    def parse_expression(self, source):
        from lexer.lexer import Lexer

        lexer = Lexer(source)
        tokens = lexer.tokenize()

        parser = Parser(
            tokens,
            self.identifiers,
            self.constants,
            self.poliz
        )

        parser.parse_expression()

        return self.poliz.entries

    def test_addition(self):
        entries = self.parse_expression("a + b")

        self.assertEqual(
            [entry.type for entry in entries],
            [
                EntryType.VAR,
                EntryType.VAR,
                EntryType.CMD
            ]
        )

        self.assertEqual(
            entries[-1].index,
            Command.ADD
        )

    def test_operator_precedence(self):
        entries = self.parse_expression("a + b * 5")

        commands = [
            entry.index
            for entry in entries
            if entry.type == EntryType.CMD
        ]

        self.assertEqual(
            commands,
            [Command.MUL, Command.ADD]
        )

    def test_unary_minus(self):
        entries = self.parse_expression("-5")

        self.assertEqual(
            entries[-1].index,
            Command.NEG
        )

    def test_comparison(self):
        entries = self.parse_expression("a < b")

        self.assertEqual(
            entries[-1].index,
            Command.CMPL
        )

    

if __name__ == "__main__":
    unittest.main()
