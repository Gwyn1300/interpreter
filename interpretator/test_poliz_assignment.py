import unittest

from parser.parser import Parser
from lexer.lexer import Lexer

from poliz.generator import PolizGenerator
from poliz.constants import ConstantTable
from poliz.entries import EntryType
from poliz.commands import Command

from identifiers.identifier_table import (
    IdentifierTable,
    Identifier
)


class TestPolizAssignment(unittest.TestCase):

    def setUp(self):
        self.identifiers = IdentifierTable()
        self.constants = ConstantTable()
        self.poliz = PolizGenerator()

        self.identifiers.insert(Identifier("a", "int"))
        self.identifiers.insert(Identifier("b", "int"))

    def test_simple_assignment(self):
        lexer = Lexer("a = b + 5;")
        tokens = lexer.tokenize()

        parser = Parser(
            tokens,
            self.identifiers,
            self.constants,
            self.poliz
        )

        parser.parse_assignment()
        

        self.assertEqual(
            [entry.type for entry in self.poliz.entries],
            [
                EntryType.VAR,
                EntryType.VAR,
                EntryType.CONST,
                EntryType.CMD,
                EntryType.CMD
            ]
        )

        self.assertEqual(
            self.poliz.entries[-2].index,
            Command.ADD
        )

        self.assertEqual(
            self.poliz.entries[-1].index,
            Command.SET
        )
    def test_declaration_with_initial_value(self):
        lexer = Lexer("int a = 5;")
        tokens = lexer.tokenize()

        parser = Parser(
            tokens,
            self.identifiers,
            self.constants,
            self.poliz
        )

        parser.parse_variable_declaration()

        self.assertEqual(
            [entry.type for entry in self.poliz.entries],
            [
                EntryType.VAR,
                EntryType.CONST,
                EntryType.CMD
            ]
        )

        self.assertEqual(
            self.poliz.entries[-1].index,
            Command.SET
        )

    def test_declaration_with_initial_value(self):
        identifiers = IdentifierTable()
        constants = ConstantTable()
        poliz = PolizGenerator()

        lexer = Lexer("int a = 5;")
        tokens = lexer.tokenize()

        parser = Parser(tokens, identifiers, constants, poliz)
        parser.parse_variable_declaration()

        self.assertEqual(
            [entry.type for entry in poliz.entries],
            [
                EntryType.VAR,
                EntryType.CONST,
                EntryType.CMD
            ]
        )

        self.assertEqual(
            poliz.entries[-1].index,
            Command.SET
        )

    def test_constant_declaration(self):
        identifiers = IdentifierTable()
        constants = ConstantTable()
        poliz = PolizGenerator()

        lexer = Lexer("const a = 10;")
        tokens = lexer.tokenize()

        parser = Parser(tokens, identifiers, constants, poliz)
        parser.parse_constant_declaration()


        self.assertEqual(
            [entry.type for entry in poliz.entries],
            [
                EntryType.VAR,
                EntryType.CONST,
                EntryType.CMD
            ]
        )

        self.assertEqual(
            poliz.entries[-1].index,
            Command.SET
        )

        identifier = identifiers.lookup("a")
        self.assertTrue(identifier.is_const)

    def test_read_statement(self):
        self.poliz = PolizGenerator()

        lexer = Lexer("read(a);")
        tokens = lexer.tokenize()

        parser = Parser(
            tokens,
            self.identifiers,
            self.constants,
            self.poliz
        )

        parser.parse_read_statement()

        self.assertEqual(
            [entry.type for entry in self.poliz.entries],
            [EntryType.VAR, EntryType.CMD]
        )

        self.assertEqual(
            self.poliz.entries[-1].index,
            Command.READ
        )

    def test_write_statement(self):
        self.poliz = PolizGenerator()

        lexer = Lexer("write(a + 5);")
        tokens = lexer.tokenize()

        parser = Parser(
            tokens,
            self.identifiers,
            self.constants,
            self.poliz
        )

        parser.parse_write_statement()

        self.assertEqual(
            [entry.type for entry in self.poliz.entries],
            [
                EntryType.VAR,
                EntryType.CONST,
                EntryType.CMD,
                EntryType.CMD
            ]
        )

        self.assertEqual(
            self.poliz.entries[-1].index,
            Command.WRITE
        )

    def test_if_without_else(self):
        identifiers = IdentifierTable()
        identifiers.insert(Identifier("a", "int"))
    
        constants = ConstantTable()
        poliz = PolizGenerator()
    
        lexer = Lexer("""
            if (a < 10) {
                a = 5;
            }
        """)
    
        parser = Parser(
            lexer.tokenize(),
            identifiers,
            constants,
            poliz
        )
    
        parser.parse_if_statement()
    
        # Проверяем условие: a < 10
        self.assertEqual(poliz.entries[0].type, EntryType.VAR)
        self.assertEqual(poliz.entries[1].type, EntryType.CONST)
        self.assertEqual(poliz.entries[2].index, Command.CMPL)
    
        # Проверяем условный переход
        self.assertEqual(poliz.entries[3].index, Command.JZ)
        self.assertEqual(poliz.entries[4].type, EntryType.CMD_PTR)
    
        # JZ должен вести за пределы блока if
        self.assertEqual(
            poliz.entries[4].index,
            poliz.position
        )

    def test_if_with_else(self):
        identifiers = IdentifierTable()
        identifiers.insert(Identifier("a", "int"))

        constants = ConstantTable()
        poliz = PolizGenerator()

        lexer = Lexer("""
            if (a < 10) {
                a = 5;
            } else {
                a = 20;
            }
        """)

        parser = Parser(
            lexer.tokenize(),
            identifiers,
            constants,
            poliz
        )

        parser.parse_if_statement()

        # Проверяем условие: a < 10
        self.assertEqual(poliz.entries[0].index, identifiers.lookup("a").index)
        self.assertEqual(poliz.entries[1].type, EntryType.CONST)
        self.assertEqual(poliz.entries[2].index, Command.CMPL)

        # Проверяем JZ
        self.assertEqual(poliz.entries[3].index, Command.JZ)
        self.assertEqual(poliz.entries[4].type, EntryType.CMD_PTR)

        # Проверяем JMP
        self.assertEqual(poliz.entries[8].index, Command.JMP)
        self.assertEqual(poliz.entries[9].type, EntryType.CMD_PTR)

        # JZ должен вести на начало else (позиция 10)
        self.assertEqual(poliz.entries[4].index, 10)

        # JMP должен вести за пределы else
        self.assertEqual(poliz.entries[9].index, poliz.position)

        # Проверяем конечную длину ПОЛИЗа
        self.assertEqual(poliz.position, 13)

    def test_addition_poliz(self):
        identifiers = IdentifierTable()
        identifiers.insert(Identifier("a", "int"))
        identifiers.insert(Identifier("b", "int"))

        constants = ConstantTable()
        poliz = PolizGenerator()

        lexer = Lexer("a + b;")

        parser = Parser(
            lexer.tokenize(),
            identifiers,
            constants,
            poliz
        )

        parser.parse_expression()
        '''
        # Вывод ПОЛИЗа
        print("\nПОЛИЗ для a + b:")
        for i, entry in enumerate(poliz.entries):
            if entry.type == EntryType.CMD:
                print(i, entry.type.name, Command(entry.index).name)
            else:
                print(i, entry.type.name, entry.index)
        '''
        # Проверки
        self.assertEqual(poliz.position, 3)

        self.assertEqual(poliz.entries[0].type, EntryType.VAR)
        self.assertEqual(poliz.entries[0].index, 0)

        self.assertEqual(poliz.entries[1].type, EntryType.VAR)
        self.assertEqual(poliz.entries[1].index, 1)

        self.assertEqual(poliz.entries[2].type, EntryType.CMD)
        self.assertEqual(poliz.entries[2].index, Command.ADD)

    def test_addition_with_multiplication_poliz(self):
        identifiers = IdentifierTable()
        identifiers.insert(Identifier("a", "int"))
        identifiers.insert(Identifier("b", "int"))

        constants = ConstantTable()
        poliz = PolizGenerator()

        lexer = Lexer("a + b * 5;")

        parser = Parser(
            lexer.tokenize(),
            identifiers,
            constants,
            poliz
        )

        parser.parse_expression()

        self.assertEqual(poliz.position, 5)

        self.assertEqual(poliz.entries[0].type, EntryType.VAR)
        self.assertEqual(poliz.entries[1].type, EntryType.VAR)
        self.assertEqual(poliz.entries[2].type, EntryType.CONST)

        self.assertEqual(poliz.entries[3].index, Command.MUL)
        self.assertEqual(poliz.entries[4].index, Command.ADD)

    def test_while_poliz(self):
        identifiers = IdentifierTable()
        identifiers.insert(Identifier("a", "int"))

        constants = ConstantTable()
        poliz = PolizGenerator()

        lexer = Lexer("""
            while (a < 10) {
                a = a + 1;
            }
        """)

        parser = Parser(
            lexer.tokenize(),
            identifiers,
            constants,
            poliz
        )

        parser.parse_while_statement()

    def test_while_with_nested_if_poliz(self):
        identifiers = IdentifierTable()
        identifiers.insert(Identifier("a", "int"))
    
        constants = ConstantTable()
        poliz = PolizGenerator()
    
        lexer = Lexer("""
            while (a < 10) {
                if (a < 5) {
                    a = a + 1;
                }
            }
        """)
    
        parser = Parser(
            lexer.tokenize(),
            identifiers,
            constants,
            poliz
        )
    
        parser.parse_while_statement()
    
        for i, entry in enumerate(poliz.entries):
            print(i, entry.type.name, entry.index)
    
if __name__ == "__main__":
    unittest.main()