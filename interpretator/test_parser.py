
import unittest

from lexer.lexer import Lexer
from parser.parser import Parser
from parser.errors import ParserError
from identifiers.identifier_table import (
    Identifier,
    IdentifierTable,
    UndefinedIdentifierError,
    DuplicateIdentifierError
)
from poliz.constants import ConstantTable
from poliz.generator import PolizGenerator
from lexer.lexer import Lexer
from parser.parser import Parser
from poliz.entries import EntryType
from poliz.commands import Command

def parse(source):
    """Запускает лексический и синтаксический анализ."""
    lexer = Lexer(source)
    tokens = lexer.tokenize()

    identifiers = IdentifierTable()
    constants = ConstantTable()
    poliz = PolizGenerator()

    parser = Parser(
        tokens,
        identifier_table=identifiers,
        constant_table=constants,
        poliz=poliz
    )

    return parser.parse_program()


class TestParser(unittest.TestCase):

    # ==========================================
    # 1. Проверка объявлений
    # ==========================================

    def test_empty_program(self):
        self.assertTrue(parse(""))

    def test_integer_declaration(self):
        self.assertTrue(parse("int x;"))

    def test_float_declaration(self):
        self.assertTrue(parse("float x;"))

    def test_string_declaration(self):
        self.assertTrue(parse("string name;"))

    def test_integer_initialization(self):
        self.assertTrue(parse("int x = 10;"))

    def test_float_initialization(self):
        self.assertTrue(parse("float x = 2.5;"))

    def test_string_initialization(self):
        self.assertTrue(parse('string name = "Alex";'))

    def test_constant_integer(self):
        self.assertTrue(parse("const MAX = 100;"))

    def test_constant_float(self):
        self.assertTrue(parse("const PI = 3.14;"))

    def test_constant_string(self):
        self.assertTrue(parse('const NAME = "Alex";'))

    def test_multiple_declarations(self):
        source = """
        int x;
        float y = 2.5;
        string name = "Alex";
        const MAX = 100;
        """
        self.assertTrue(parse(source))

    # ==========================================
    # 2. Проверка арифметических выражений
    # ==========================================

    def test_addition(self):
        self.assertTrue(parse("int x = 1 + 2;"))

    def test_subtraction(self):
        self.assertTrue(parse("int x = 5 - 2;"))

    def test_multiplication(self):
        self.assertTrue(parse("int x = 3 * 4;"))

    def test_operator_precedence(self):
        self.assertTrue(parse("int x = 2 + 3 * 4;"))

    def test_parentheses(self):
        self.assertTrue(parse("int x = (2 + 3) * 4;"))

    def test_unary_minus(self):
        self.assertTrue(parse("int x = -10;"))

    def test_nested_unary_minus(self):
        self.assertTrue(parse("int x = --10;"))

    # ==========================================
    # 3. Проверка логических выражений
    # ==========================================

    def test_comparison(self):
        self.assertTrue(parse("int x = 1 + (2 + 1);"))

  
    # ==========================================
    # 4. Проверка блоков
    # ==========================================

    def test_empty_block(self):
        self.assertTrue(parse("{}"))

    def test_block_with_declaration(self):
        self.assertTrue(parse("{ int x; }"))

    def test_block_with_initialization(self):
        self.assertTrue(parse("{ int x = 10; }"))

    def test_block_with_multiple_statements(self):
        source = """
        {
            int x = 10;
            float y = 2.5;
            string name = "Alex";
        }
        """
        self.assertTrue(parse(source))

    def test_nested_blocks(self):
        source = """
        {
            int x = 10;

            {
                int y = 20;
            }
        }
        """
        self.assertTrue(parse(source))

    def test_multiple_blocks(self):
        source = """
        {
            int x;
        }

        {
            int y;
        }
        """
        self.assertTrue(parse(source))

    # ==========================================
    # 5. Проверка синтаксических ошибок
    # ==========================================

    def test_missing_semicolon(self):
        with self.assertRaises(ParserError):
            parse("int x = 10")

    def test_missing_identifier(self):
        with self.assertRaises(ParserError):
            parse("int ;")

    def test_missing_initializer(self):
        with self.assertRaises(ParserError):
            parse("int x = ;")

    def test_missing_constant_value(self):
        with self.assertRaises(ParserError):
            parse("const MAX = ;")

    def test_missing_closing_brace(self):
        with self.assertRaises(ParserError):
            parse("{ int x;")

    def test_unexpected_closing_brace(self):
        with self.assertRaises(ParserError):
            parse("}")

    def test_missing_closing_parenthesis(self):
        with self.assertRaises(ParserError):
            parse("int x = (2 + 3;")

    def test_invalid_expression(self):
        with self.assertRaises(ParserError):
            parse("int x = 10 + ;")

    def test_chained_comparison(self):
        with self.assertRaises(ParserError):
            parse("int x = 1 < 2 < 3;")

    def test_if_without_else(self):
        source = """
        if (1 > 0) {
            int x = 10;
        }
        """
        self.assertTrue(parse(source))
    
    
    def test_if_with_else(self):
        source = """
        if (1 > 0) {
            int x = 10;
        } else {
            int y = 20;
        }
        """
        self.assertTrue(parse(source))


    def test_if_with_complex_condition(self):
        source = """
        if ((1 > 0) and (2 < 3)) {
            int x = 10;
        }
        """
        self.assertTrue(parse(source))


    def test_nested_if(self):
        source = """
        if (1 > 0) {
            if (2 > 1) {
                int x = 10;
            } else {
                int y = 20;
            }
        }
        """
        self.assertTrue(parse(source))


    def test_if_missing_parenthesis(self):
        with self.assertRaises(ParserError):
            parse("if 1 > 0 { int x = 10; }")


    def test_if_missing_block(self):
        with self.assertRaises(ParserError):
            parse("if (1 > 0) int x = 10;")



    def test_assignment_missing_identifier(self):
        with self.assertRaises(ParserError):
            parse("= 10;")


    def test_read_after_declaration(self):
        self.assertTrue(parse("""
            int x;
            read(x);
        """))


    def test_multiple_read_statements(self):
        self.assertTrue(parse("""
            int x;
            int y;
            read(x);
            read(y);
        """))



    def test_read_missing_identifier(self):
        with self.assertRaises(ParserError):
            parse("read();")

    def test_write_integer(self):
        self.assertTrue(parse("write(10);"))


    def test_write_float(self):
        self.assertTrue(parse("write(3.14);"))


    def test_write_string(self):
        self.assertTrue(parse('write("Hello");'))


    def test_write_missing_parenthesis(self):
        with self.assertRaises(ParserError):
            parse("write x;")


    def test_write_missing_expression(self):
        with self.assertRaises(ParserError):
            parse("write();")

    def test_while_simple(self):
        self.assertTrue(parse("""
            while (1 < 10) {
                int x = 5;
            }
        """))


    def test_while_with_assignment(self):
        self.assertTrue(parse("""
            int x = 0;

            while (x < 10) {
                x = x + 1;
            }
        """))


    def test_while_missing_parenthesis(self):
        with self.assertRaises(ParserError):
            parse("while x < 10 { int y; }")


    def test_full_program(self):
        source = """
        int x = 0;
        int limit = 10;

        read(x);

        while (x < limit) {
            if (x < 5) {
                x = x + 1;
            } else {
                x = x + 2;
            }
        }

        write(x);
        """

        self.assertTrue(parse(source))

    def test_nested_control_structures(self):
        source = """
        int x = 0;

        while (x < 10) {
            if (x > 5) {
                while (x < 15) {
                    x = x + 1;
                }
            } else {
                x = x + 2;
            }
        }
        """

        self.assertTrue(parse(source))

    def test_error_inside_nested_block(self):
        source = """
        if (1 > 0) {
            while (2 > 1) {
                int x = ;
            }
        }
        """

        with self.assertRaises(ParserError):
            parse(source)

    def create_parser(self, source):
        identifiers = IdentifierTable()
        identifiers.insert(Identifier("a", "int"))

        lexer = Lexer(source)
        return Parser(
            lexer.tokenize(),
            identifier_table=identifiers,
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )
    
    def test_primary_integer_type(self):
        parser = self.create_parser("123")
        self.assertEqual(parser.parse_primary(), "int")


    def test_primary_float_type(self):
        parser = self.create_parser("12.5")
        self.assertEqual(parser.parse_primary(), "float")


    def test_primary_string_type(self):
        parser = self.create_parser('"hello"')
        self.assertEqual(parser.parse_primary(), "string")


    def test_primary_identifier_type(self):
        parser = self.create_parser("a")

        identifier = parser.identifier_table.lookup("a")
        identifier.initialized = True

        self.assertEqual(parser.parse_primary(), "int")

    '''
    def test_primary_parentheses_type(self):
        parser = self.create_parser("(123)")
        self.assertEqual(parser.parse_primary(), "int")

    
    def test_primary_parentheses_type(self):
        parser = self.create_parser("(123)")
        parser.parse_primary()
        self.assertEqual(parser.current_token.lexeme, ")")
    '''
    def test_unary_minus_integer_type(self):
        parser = self.create_parser("-123")
        self.assertEqual(parser.parse_unary(), "int")


    def test_unary_minus_float_type(self):
        parser = self.create_parser("-12.5")
        self.assertEqual(parser.parse_unary(), "float")


    def test_unary_minus_string_error(self):
        parser = self.create_parser('-"hello"')

        with self.assertRaises(ParserError):
            parser.parse_unary()

    def test_multiplication_integer_type(self):
        parser = self.create_parser("5 * 3")
        self.assertEqual(parser.parse_term(), "int")


    def test_multiplication_float_type(self):
        parser = self.create_parser("2.5 * 3.5")
        self.assertEqual(parser.parse_term(), "float")


    def test_division_integer_type(self):
        parser = self.create_parser("10 / 2")
        self.assertEqual(parser.parse_term(), "int")


    def test_multiplication_different_types_error(self):
        parser = self.create_parser("5 * 2.5")

        with self.assertRaises(ParserError):
            parser.parse_term()


    def test_multiplication_string_error(self):
        parser = self.create_parser('5 * "hello"')

        with self.assertRaises(ParserError):
            parser.parse_term()

    def test_addition_integer_type(self):
        parser = self.create_parser("5 + 3")
        self.assertEqual(parser.parse_additive(), "int")


    def test_addition_float_type(self):
        parser = self.create_parser("2.5 + 3.5")
        self.assertEqual(parser.parse_additive(), "float")


    def test_subtraction_integer_type(self):
        parser = self.create_parser("5 - 3")
        self.assertEqual(parser.parse_additive(), "int")


    def test_addition_different_types_error(self):
        parser = self.create_parser("5 + 2.5")

        with self.assertRaises(ParserError):
            parser.parse_additive()


    def test_addition_string_error(self):
        parser = self.create_parser('"hello" + "world"')

        with self.assertRaises(ParserError):
            parser.parse_additive()

    def test_comparison_integer_type(self):
        parser = self.create_parser("5 < 10")
        self.assertEqual(parser.parse_comparison(), "bool")


    def test_comparison_float_type(self):
        parser = self.create_parser("2.5 >= 1.5")
        self.assertEqual(parser.parse_comparison(), "bool")


    def test_comparison_string_type(self):
        parser = self.create_parser('"abc" == "def"')
        self.assertEqual(parser.parse_comparison(), "bool")


    def test_comparison_different_types_error(self):
        parser = self.create_parser("5 == 2.5")

        with self.assertRaises(ParserError):
            parser.parse_comparison()

    


    def test_not_integer_error(self):
        parser = self.create_parser("not 5")

        with self.assertRaises(ParserError):
            parser.parse_not_expression()

    def test_additive_returns_type(self):
        parser = self.create_parser("5")
        self.assertEqual(parser.parse_additive(), "int")


    def test_comparison_returns_bool(self):
        parser = self.create_parser("5 < 10")
        self.assertEqual(parser.parse_comparison(), "bool")


    def test_not_string_error(self):
        parser = self.create_parser('not "hello"')

        with self.assertRaises(ParserError):
            parser.parse_not_expression()

    def test_not_debug(self):
        parser = self.create_parser("(5 < 10)")
        result = parser.parse_not_expression()

        print("Результат:", result)
        self.assertEqual(result, "bool")

    def test_parentheses_type_debug(self):
        parser = self.create_parser("(5 < 10)")
        result = parser.parse_primary()
    
        print("Результат:", result)
        self.assertEqual(result, "bool")

    def test_integer_initialization_wrong_type(self):
        with self.assertRaises(ParserError):
            parse('int x = 12.5;')

    def test_float_initialization_wrong_type(self):
        with self.assertRaises(ParserError):
            parse('float x = "hello";')

    def test_string_initialization_wrong_type(self):
        with self.assertRaises(ParserError):
            parse('string x = 100;')

    def test_assignment_same_type(self):
        self.assertTrue(parse("int x = 10; x = 20;"))

    def test_assignment_different_type(self):
        with self.assertRaises(ParserError):
            parse('int x = 10; x = "hello";')

    def test_assignment_float_to_int(self):
        with self.assertRaises(ParserError):
            parse("int x = 10; x = 12.5;")
    
    def test_assignment_to_const(self):
        source = """
        const x = 10;
        x = 20;
        """

        with self.assertRaises(ParserError):
            parse(source)

    def test_read_const(self):
        source = """
        const x = 10;
        read(x);
        """

        with self.assertRaises(ParserError):
            parse(source)

    def test_outer_variable_access_from_inner_scope(self):
        source = """
        int x = 10;

        {
            int y = 20;
            x = 30;
        }
        """

        self.assertTrue(parse(source))

    def test_inner_variable_not_accessible_outside_scope(self):
        source = """
        {
            int y = 20;
        }

        y = 30;
        """

        with self.assertRaises(UndefinedIdentifierError):
            parse(source)

    def test_variable_shadowing(self):
        source = """
        int x = 10;

        {
            int x = 20;
            x = 30;
        }

        x = 40;
        """

        self.assertTrue(parse(source))

    def test_duplicate_declaration_same_scope(self):
        source = """
        int x = 10;
        int x = 20;
        """

        with self.assertRaises(DuplicateIdentifierError):
            parse(source)

    def test_duplicate_declaration_nested_scope(self):
        source = """
        int x = 10;

        {
            int x = 20;
        }
        """

        self.assertTrue(parse(source))

    def test_if_condition_bool(self):
        source = """
        int x = 10;

        if (x > 5) {
            write(x);
        }
        """

        self.assertTrue(parse(source))


    def test_if_condition_int_error(self):
        source = """
        int x = 10;

        if (x) {
            write(x);
        }
        """

        with self.assertRaises(ParserError):
            parse(source)

    def test_while_condition_bool(self):
        source = """
        int x = 10;

        while (x > 0) {
            x = x - 1;
        }
        """

        self.assertTrue(parse(source))


    def test_while_condition_int_error(self):
        source = """
        int x = 10;

        while (x) {
            x = x - 1;
        }
        """

        with self.assertRaises(ParserError):
            parse(source)

    def test_read_initializes_variable(self):
        source = """
        int x;
        read(x);
        """

        lexer = Lexer(source)
        tokens = lexer.tokenize()

        identifiers = IdentifierTable()
        constants = ConstantTable()
        poliz = PolizGenerator()

        parser = Parser(
            tokens,
            identifier_table=identifiers,
            constant_table=constants,
            poliz=poliz
        )

        parser.parse_program()

        identifier = identifiers.lookup("x")
        self.assertTrue(identifier.initialized)

    def test_uninitialized_variable_error(self):
        source = """
        int x;
        write(x);
        """

        with self.assertRaises(ParserError):
            parse(source)


    def test_initialized_variable_success(self):
        source = """
        int x;
        read(x);
        write(x);
        """

        self.assertTrue(parse(source))

    def test_assignment_initializes_variable(self):
        parser = self.create_parser("a = 10;")

        parser.parse_assignment()

        identifier = parser.identifier_table.lookup("a")
        self.assertTrue(identifier.initialized)
    
    def test_uninitialized_variable_error(self):
        parser = self.create_parser("a")

        with self.assertRaises(ParserError):
            parser.parse_primary()

    def test_poliz_arithmetic_precedence(self):
        parser = self.create_parser("a + 10 * 2")

        identifier = parser.identifier_table.lookup("a")
        identifier.initialized = True

        result_type = parser.parse_expression()

        entries = parser.poliz.get_entries()

        self.assertEqual(result_type, "int")

        self.assertEqual(
            [entry.type for entry in entries],
            [
                EntryType.VAR,
                EntryType.CONST,
                EntryType.CONST,
                EntryType.CMD,
                EntryType.CMD
            ]
        )

        self.assertEqual(entries[0].index, identifier.index)
        self.assertEqual(parser.constant_table.get(entries[1].index), 10)
        self.assertEqual(parser.constant_table.get(entries[2].index), 2)

        self.assertEqual(Command(entries[3].index), Command.MUL)
        self.assertEqual(Command(entries[4].index), Command.ADD)

    def test_poliz_subtraction_associativity(self):
        parser = self.create_parser("a - 10 - 2")

        identifier = parser.identifier_table.lookup("a")
        identifier.initialized = True

        parser.parse_expression()

        entries = parser.poliz.get_entries()

        self.assertEqual(len(entries), 5)

        self.assertEqual(Command(entries[2].index), Command.SUB)
        self.assertEqual(Command(entries[4].index), Command.SUB)


    def test_poliz_logical_expression(self):
        parser = self.create_parser("a < 10 and not (a == 5)")

        identifier = parser.identifier_table.lookup("a")
        identifier.initialized = True

        result_type = parser.parse_expression()

        entries = parser.poliz.get_entries()

        self.assertEqual(result_type, "bool")

        commands = [
            Command(entry.index)
            for entry in entries
            if entry.type == EntryType.CMD
        ]

        self.assertEqual(
            commands,
            [
                Command.CMPL,
                Command.CMPE,
                Command.NOT,
                Command.AND
            ]
        )

    def test_poliz_and_or_precedence(self):
        parser = self.create_parser(
            "a < 10 or a > 20 and a <> 15"
        )

        identifier = parser.identifier_table.lookup("a")
        identifier.initialized = True

        result_type = parser.parse_expression()

        entries = parser.poliz.get_entries()

        commands = [
            Command(entry.index)
            for entry in entries
            if entry.type == EntryType.CMD
        ]

        self.assertEqual(result_type, "bool")

        self.assertEqual(
            commands,
            [
                Command.CMPL,
                Command.CMPG,
                Command.CMPNE,
                Command.AND,
                Command.OR
            ]
        )

    def test_poliz_assignment(self):
        parser = self.create_parser("a = 10 + 20;")

        parser.parse_assignment()

        entries = parser.poliz.get_entries()

        self.assertEqual(len(entries), 5)

        self.assertEqual(entries[0].type, EntryType.VAR)
        self.assertEqual(entries[1].type, EntryType.CONST)
        self.assertEqual(entries[2].type, EntryType.CONST)

        self.assertEqual(
            Command(entries[3].index),
            Command.ADD
        )

        self.assertEqual(
            Command(entries[4].index),
            Command.SET
        )
    def test_poliz_variable_declaration(self):
        identifiers = IdentifierTable()
        constants = ConstantTable()
        poliz = PolizGenerator()

        lexer = Lexer("int a = 10 + 20;")

        parser = Parser(
            lexer.tokenize(),
            identifier_table=identifiers,
            constant_table=constants,
            poliz=poliz
        )

        parser.parse_variable_declaration()

        entries = parser.poliz.get_entries()

        self.assertEqual(len(entries), 5)

        self.assertEqual(entries[0].type, EntryType.VAR)
        self.assertEqual(entries[1].type, EntryType.CONST)
        self.assertEqual(entries[2].type, EntryType.CONST)

        self.assertEqual(Command(entries[3].index), Command.ADD)
        self.assertEqual(Command(entries[4].index), Command.SET)

        identifier = parser.identifier_table.lookup("a")
        self.assertTrue(identifier.initialized)

    def test_poliz_if_without_else(self):
        source = """
            int a = 10;

            if (a > 5) {
                a = 20;
            }
        """

        lexer = Lexer(source)

        parser = Parser(
            lexer.tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        commands = [
            (i, Command(entry.index))
            for i, entry in enumerate(entries)
            if entry.type == EntryType.CMD
        ]

        self.assertIn((6, Command.JZ), commands)

        self.assertEqual(entries[7].type, EntryType.CMD_PTR)
        self.assertEqual(entries[7].index, len(entries))

    def test_poliz_if_else(self):
        source = """
            int a = 10;

            if (a > 5) {
                a = 20;
            } else {
                a = 30;
            }
        """

        lexer = Lexer(source)

        parser = Parser(
            lexer.tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        # Ищем условный переход
        jz_index = next(
            i for i, entry in enumerate(entries)
            if entry.type == EntryType.CMD
            and Command(entry.index) == Command.JZ
        )

        # Ищем безусловный переход
        jmp_index = next(
            i for i, entry in enumerate(entries)
            if entry.type == EntryType.CMD
            and Command(entry.index) == Command.JMP
        )

        # Адрес JZ должен вести к началу else
        self.assertEqual(
            entries[jz_index + 1].type,
            EntryType.CMD_PTR
        )
        self.assertEqual(
            entries[jz_index + 1].index,
            jmp_index + 2
        )

        # Адрес JMP должен вести за всю конструкцию
        self.assertEqual(
            entries[jmp_index + 1].type,
            EntryType.CMD_PTR
        )
        self.assertEqual(
            entries[jmp_index + 1].index,
            len(entries)
        )

    def test_poliz_while(self):
        source = """
            int a = 10;

            while (a > 0) {
                a = a - 1;
            }
        """

        lexer = Lexer(source)

        parser = Parser(
            lexer.tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        # Находим индекс команды JZ
        jz_index = next(
            i for i, entry in enumerate(entries)
            if entry.type == EntryType.CMD
            and Command(entry.index) == Command.JZ
        )

        # Находим индекс команды JMP
        jmp_index = next(
            i for i, entry in enumerate(entries)
            if entry.type == EntryType.CMD
            and Command(entry.index) == Command.JMP
        )

        # Проверяем адрес выхода из цикла
        self.assertEqual(
            entries[jz_index + 1].type,
            EntryType.CMD_PTR
        )
        self.assertEqual(
            entries[jz_index + 1].index,
            len(entries)
        )

        # Проверяем возврат к началу условия
        self.assertEqual(
            entries[jmp_index + 1].type,
            EntryType.CMD_PTR
        )
        self.assertEqual(
            entries[jmp_index + 1].index,
            3
        )

    def test_poliz_nested_if_in_while(self):
        source = """
            int a = 10;

            while (a > 0) {
                if (a > 5) {
                    a = a - 1;
                }
            }
        """

        lexer = Lexer(source)

        parser = Parser(
            lexer.tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        # Собираем все команды переходов
        jumps = [
            (i, Command(entry.index))
            for i, entry in enumerate(entries)
            if entry.type == EntryType.CMD
            and Command(entry.index) in (Command.JZ, Command.JMP)
        ]

        jz_indexes = [
            i for i, command in jumps
            if command == Command.JZ
        ]

        jmp_indexes = [
            i for i, command in jumps
            if command == Command.JMP
        ]

        # В программе два условных перехода:
        # один для while, второй для if
        self.assertEqual(len(jz_indexes), 2)

        # Один безусловный переход — возврат в начало while
        self.assertEqual(len(jmp_indexes), 1)

        # Адрес выхода из while — за пределы всей конструкции
        self.assertEqual(
            entries[jz_indexes[0] + 1].index,
            len(entries)
        )

        # Адрес выхода из if — на команду возврата while
        self.assertEqual(
            entries[jz_indexes[1] + 1].index,
            jmp_indexes[0]
        )

        # JMP возвращает к началу условия while
        self.assertEqual(
            entries[jmp_indexes[0] + 1].index,
            3
        )
    def test_poliz_nested_if_else(self):
        source = """
            int a = 10;

            if (a > 5) {
                if (a > 8) {
                    a = 1;
                } else {
                    a = 2;
                }
            } else {
                a = 3;
            }
        """

        lexer = Lexer(source)

        parser = Parser(
            lexer.tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        print("\n========== ПОЛИЗ ==========")

        for i, entry in enumerate(entries):
            if entry.type == EntryType.CMD:
                print(i, "CMD", Command(entry.index).name)
            elif entry.type == EntryType.CMD_PTR:
                print(i, "CMD_PTR", entry.index)
            else:
                print(i, entry.type.name, entry.index)

        print("===========================\n")

        self.assertEqual(len(entries) > 0, True)

    def test_poliz_nested_while(self):
        source = """
            int a = 10;
    
            while (a > 0) {
                while (a > 5) {
                    a = a - 1;
                }
                a = a - 1;
            }
        """
    
        lexer = Lexer(source)
    
        parser = Parser(
            lexer.tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )
    
        parser.parse_program()
    
        entries = parser.poliz.get_entries()
    
        print("\n========== ПОЛИЗ ==========")
    
        for i, entry in enumerate(entries):
            if entry.type == EntryType.CMD:
                print(i, "CMD", Command(entry.index).name)
            elif entry.type == EntryType.CMD_PTR:
                print(i, "CMD_PTR", entry.index)
            else:
                print(i, entry.type.name, entry.index)
    
        print("===========================\n")
    
        self.assertEqual(len(entries) > 0, True)

    def test_poliz_nested_while(self):
        source = """
            int a = 10;

            while (a > 0) {
                while (a > 5) {
                    a = a - 1;
                }
                a = a - 1;
            }
        """

        lexer = Lexer(source)

        parser = Parser(
            lexer.tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        print("\n========== ПОЛИЗ ==========")

        for i, entry in enumerate(entries):
            if entry.type == EntryType.CMD:
                print(i, "CMD", Command(entry.index).name)
            elif entry.type == EntryType.CMD_PTR:
                print(i, "CMD_PTR", entry.index)
            else:
                print(i, entry.type.name, entry.index)

        print("===========================\n")

        self.assertTrue(len(entries) > 0)


    def test_poliz_read_write(self):
        source = """
            int a;
            read(a);
            write(a);
        """

        lexer = Lexer(source)

        parser = Parser(
            lexer.tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        print("\n========== ПОЛИЗ ==========")

        for i, entry in enumerate(entries):
            if entry.type == EntryType.CMD:
                print(i, "CMD", Command(entry.index).name)
            elif entry.type == EntryType.CMD_PTR:
                print(i, "CMD_PTR", entry.index)
            else:
                print(i, entry.type.name, entry.index)

        print("===========================\n")

        self.assertEqual(
            [entry.index for entry in entries if entry.type == EntryType.CMD],
            [
                Command.READ,
                Command.WRITE
            ]
        )    

    def test_poliz_multiple_write(self):
        source = """
            int a = 10;
            float b = 2.5;
            string c = "hello";

            write(a);
            write(b);
            write(c);
        """

        lexer = Lexer(source)

        parser = Parser(
            lexer.tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        print("\n========== ПОЛИЗ ==========")

        for i, entry in enumerate(entries):
            if entry.type == EntryType.CMD:
                print(i, "CMD", Command(entry.index).name)
            elif entry.type == EntryType.CMD_PTR:
                print(i, "CMD_PTR", entry.index)
            else:
                print(i, entry.type.name, entry.index)

        print("===========================\n")

        write_count = sum(
            entry.type == EntryType.CMD and entry.index == Command.WRITE
            for entry in entries
        )

        self.assertEqual(write_count, 3)

    def test_poliz_unary_negation(self):
        source = """
            int a = 10;
            int b = -a;
        """

        lexer = Lexer(source)

        parser = Parser(
            lexer.tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        print("\n========== ПОЛИЗ ==========")

        for i, entry in enumerate(entries):
            if entry.type == EntryType.CMD:
                print(i, "CMD", Command(entry.index).name)
            elif entry.type == EntryType.CMD_PTR:
                print(i, "CMD_PTR", entry.index)
            else:
                print(i, entry.type.name, entry.index)

        print("===========================\n")

        commands = [
            Command(entry.index)
            for entry in entries
            if entry.type == EntryType.CMD
        ]

        self.assertIn(Command.NEG, commands)

    def test_poliz_not_expression(self):
        source = """
            int a = 10;

            if (not (a > 5)) {
                a = 1;
            }
        """

        lexer = Lexer(source)

        parser = Parser(
            lexer.tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        for i, entry in enumerate(entries):
            if entry.type == EntryType.CMD:
                print(i, "CMD", Command(entry.index).name)
            elif entry.type == EntryType.CMD_PTR:
                print(i, "CMD_PTR", entry.index)
            else:
                print(i, entry.type.name)

        commands = [
            Command(entry.index)
            for entry in entries
            if entry.type == EntryType.CMD
        ]

        self.assertIn(Command.CMPG, commands)
        self.assertIn(Command.NOT, commands)
        self.assertIn(Command.JZ, commands)

    def test_poliz_multiplication_division_precedence(self):
        source = """
            int a = 20;
            int b = 10;
            int c = a + b * 2 / 5;
        """

        lexer = Lexer(source)

        parser = Parser(
            lexer.tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        commands = [
            Command(entry.index)
            for entry in entries
            if entry.type == EntryType.CMD
        ]

        print("Команды:", [cmd.name for cmd in commands])

        arithmetic_commands = [
            cmd for cmd in commands
            if cmd in (Command.ADD, Command.MUL, Command.DIV)
        ]

        self.assertEqual(
            arithmetic_commands,
            [Command.MUL, Command.DIV, Command.ADD]
        )

    def test_poliz_parentheses_precedence(self):
        source = """
            int a = 10;
            int b = 20;
            int c = (a + b) * 2;
        """

        parser = Parser(
            Lexer(source).tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        commands = [
            Command(entry.index)
            for entry in entries
            if entry.type == EntryType.CMD
        ]

        arithmetic_commands = [
            cmd for cmd in commands
            if cmd in (Command.ADD, Command.MUL)
        ]

        self.assertEqual(
            arithmetic_commands,
            [Command.ADD, Command.MUL]
        )

    def test_poliz_parentheses_subtraction(self):
        source = """
            int a = 30;
            int b = 10;
            int c = a - (b - 2);
        """

        parser = Parser(
            Lexer(source).tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        commands = [
            Command(entry.index)
            for entry in entries
            if entry.type == EntryType.CMD
        ]

        subtraction_commands = [
            cmd for cmd in commands
            if cmd == Command.SUB
        ]

        self.assertEqual(len(subtraction_commands), 2)

        # Проверяем позиции двух операций SUB в ПОЛИЗ.
        sub_positions = [
            i for i, entry in enumerate(entries)
            if entry.type == EntryType.CMD
            and entry.index == Command.SUB
        ]

        self.assertLess(sub_positions[0], sub_positions[1])

    def test_poliz_nested_logical_parentheses(self):
        source = """
            int a = 10;

            if ((a > 5 or a < 0) and (a <> 7 or a == 10)) {
                a = 1;
            }
        """

        parser = Parser(
            Lexer(source).tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        commands = [
            Command(entry.index)
            for entry in entries
            if entry.type == EntryType.CMD
        ]

        logical_commands = [
            cmd for cmd in commands
            if cmd in (Command.AND, Command.OR)
        ]

        self.assertEqual(
            logical_commands,
            [
                Command.OR,
                Command.OR,
                Command.AND
            ]
        )

    def test_poliz_nested_logical_parentheses(self):
        source = """
            int a = 10;

            if ((a > 5 or a < 0) and (a <> 7 or a == 10)) {
                a = 1;
            }
        """

        parser = Parser(
            Lexer(source).tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        commands = [
            Command(entry.index)
            for entry in parser.poliz.get_entries()
            if entry.type == EntryType.CMD
        ]

        logical_commands = [
            cmd for cmd in commands
            if cmd in (Command.AND, Command.OR)
        ]

        self.assertEqual(
            logical_commands,
            [
                Command.OR,
                Command.OR,
                Command.AND
            ]
        )

    def test_poliz_multiple_assignments(self):
        source = """
            int a = 10;
            int b = 20;
            int c = 30;

            a = b + 5;
            b = c - 10;
            c = a * b;
        """

        parser = Parser(
            Lexer(source).tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        commands = [
            Command(entry.index)
            for entry in entries
            if entry.type == EntryType.CMD
        ]

        self.assertEqual(
            commands,
            [
                Command.SET,  # a = 10
                Command.SET,  # b = 20
                Command.SET,  # c = 30
                Command.ADD,
                Command.SET,
                Command.SUB,
                Command.SET,
                Command.MUL,
                Command.SET
            ]
        )
    def test_poliz_unary_minus_in_expression(self):
        source = """
            int a = 10;
            int b = a * -5 + 3;
        """

        parser = Parser(
            Lexer(source).tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        commands = [
            Command(entry.index)
            for entry in entries
            if entry.type == EntryType.CMD
        ]

        arithmetic_commands = [
            cmd for cmd in commands
            if cmd in (Command.NEG, Command.MUL, Command.ADD)
        ]

        self.assertEqual(
            arithmetic_commands,
            [
                Command.NEG,
                Command.MUL,
                Command.ADD
            ]
        )

    def test_poliz_mixed_read_write_assignments(self):
        source = """
            int a;
            int b;

            read(a);
            a = a + 10;
            read(b);
            b = a * 2;
            write(a);
            write(b);
        """

        parser = Parser(
            Lexer(source).tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        commands = [
            Command(entry.index)
            for entry in parser.poliz.get_entries()
            if entry.type == EntryType.CMD
        ]

        self.assertEqual(
            commands,
            [
                Command.READ,
                Command.ADD,
                Command.SET,
                Command.READ,
                Command.MUL,
                Command.SET,
                Command.WRITE,
                Command.WRITE
            ]
        )

    def test_poliz_if_else_nested_if(self):
        source = """
            int a = 10;

            if (a > 20) {
                a = 1;
            } else {
                if (a > 10) {
                    a = 2;
                } else {
                    a = 3;
                }
            }
        """

        parser = Parser(
            Lexer(source).tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        jumps = [
            (i, Command(entry.index))
            for i, entry in enumerate(entries)
            if entry.type == EntryType.CMD
            and Command(entry.index) in (Command.JZ, Command.JMP)
        ]

        jz_indexes = [
            i for i, cmd in jumps
            if cmd == Command.JZ
        ]

        jmp_indexes = [
            i for i, cmd in jumps
            if cmd == Command.JMP
        ]

        self.assertEqual(len(jz_indexes), 2)
        self.assertEqual(len(jmp_indexes), 2)

        # Внешний JZ ведёт к вложенному if.
        self.assertEqual(
            entries[jz_indexes[0] + 1].index,
            13
        )

        # Внутренний JZ ведёт к внутреннему else.
        self.assertEqual(
            entries[jz_indexes[1] + 1].index,
            23
        )

        # Внутренний JMP ведёт за вложенный if.
        self.assertEqual(
            entries[jmp_indexes[0] + 1].index,
            26
        )

        # Внешний JMP ведёт за всю конструкцию.
        self.assertEqual(
            entries[jmp_indexes[1] + 1].index,
            len(entries)
        )

    def test_poliz_while_inside_if(self):
        source = """
            int a = 10;

            if (a > 5) {
                while (a > 0) {
                    a = a - 1;
                }
            }
        """

        parser = Parser(
            Lexer(source).tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )

        parser.parse_program()

        entries = parser.poliz.get_entries()

        jumps = [
            (i, Command(entry.index))
            for i, entry in enumerate(entries)
            if entry.type == EntryType.CMD
            and Command(entry.index) in (Command.JZ, Command.JMP)
        ]

        jz_indexes = [
            i for i, cmd in jumps
            if cmd == Command.JZ
        ]

        jmp_indexes = [
            i for i, cmd in jumps
            if cmd == Command.JMP
        ]

        self.assertEqual(len(jz_indexes), 2)
        self.assertEqual(len(jmp_indexes), 1)

        # Внешний if пропускает весь блок.
        self.assertEqual(
            entries[jz_indexes[0] + 1].index,
            len(entries)
        )

        # JZ цикла ведёт за весь цикл.
        self.assertEqual(
            entries[jz_indexes[1] + 1].index,
            len(entries)
        )

        # JMP цикла возвращает к проверке условия while.
        self.assertEqual(
            entries[jmp_indexes[0] + 1].index,
            8
        )   

    def test_poliz_if_inside_while(self):
        source = """
            int a = 10;
    
            while (a > 0) {
                if (a > 5) {
                    a = a - 1;
                } else {
                    a = 0;
                }
            }
        """
    
        parser = Parser(
            Lexer(source).tokenize(),
            identifier_table=IdentifierTable(),
            constant_table=ConstantTable(),
            poliz=PolizGenerator()
        )
    
        parser.parse_program()
    
        entries = parser.poliz.get_entries()
    
        jumps = [
            (i, Command(entry.index))
            for i, entry in enumerate(entries)
            if entry.type == EntryType.CMD
            and Command(entry.index) in (Command.JZ, Command.JMP)
        ]
    
        jz_indexes = [
            i for i, cmd in jumps
            if cmd == Command.JZ
        ]
    
        jmp_indexes = [
            i for i, cmd in jumps
            if cmd == Command.JMP
        ]
    
        self.assertEqual(len(jz_indexes), 2)
        self.assertEqual(len(jmp_indexes), 2)
    
        # JZ цикла ведёт за весь цикл.
        self.assertEqual(
            entries[jz_indexes[0] + 1].index,
            len(entries)
        )
    
        # JZ внутреннего if ведёт к блоку else.
        self.assertEqual(
            entries[jz_indexes[1] + 1].index,
            jmp_indexes[0] + 2
        )
    
        # JMP внутреннего if ведёт за конструкцию if-else.
        self.assertEqual(
            entries[jmp_indexes[0] + 1].index,
            jmp_indexes[1]
        )
    
        # JMP цикла возвращает к проверке while.
        self.assertEqual(
            entries[jmp_indexes[1] + 1].index,
            3
        )

if __name__ == "__main__":
    unittest.main(verbosity=2)
