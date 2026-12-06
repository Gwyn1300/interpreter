
import unittest

from lexer.lexer import Lexer
from parser.parser import Parser
from parser.errors import ParserError


def parse(source):
    """Запускает лексический и синтаксический анализ."""
    lexer = Lexer(source)
    tokens = lexer.tokenize()

    parser = Parser(tokens)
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

    def test_division(self):
        self.assertTrue(parse("float x = 10 / 2;"))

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
        self.assertTrue(parse("int x = 1 + (2 > 1);"))

    def test_and_expression(self):
        self.assertTrue(parse("int x = (1 > 0) and (2 > 1);"))

    def test_or_expression(self):
        self.assertTrue(parse("int x = (1 > 0) or (2 < 1);"))

    def test_not_expression(self):
        self.assertTrue(parse("int x = not (1 > 0);"))

    def test_complex_expression(self):
        source = """
        int x = 10;
        int y = 20;
        int z = not (x > y) and (x < 15 or y == 20);
        """
        self.assertTrue(parse(source))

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

    def test_unknown_statement(self):
        with self.assertRaises(ParserError):
            parse("@;")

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

    def test_simple_assignment(self):
        self.assertTrue(parse("x = 10;"))


    def test_assignment_expression(self):
        self.assertTrue(parse("x = a + b * 2;"))


    def test_assignment_with_parentheses(self):
        self.assertTrue(parse("x = (a + b) * 2;"))


    def test_assignment_with_unary_minus(self):
        self.assertTrue(parse("x = -10;"))


    def test_assignment_with_logical_expression(self):
        self.assertTrue(parse("x = (a > b) and (c < d);"))


    def test_assignment_missing_equal(self):
        with self.assertRaises(ParserError):
            parse("x 10;")


    def test_assignment_missing_semicolon(self):
        with self.assertRaises(ParserError):
            parse("x = 10")


    def test_assignment_missing_expression(self):
        with self.assertRaises(ParserError):
            parse("x = ;")


    def test_assignment_missing_identifier(self):
        with self.assertRaises(ParserError):
            parse("= 10;")

    def test_read_statement(self):
        self.assertTrue(parse("read(x);"))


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


    def test_read_missing_parenthesis(self):
        with self.assertRaises(ParserError):
            parse("read x;")


    def test_read_missing_identifier(self):
        with self.assertRaises(ParserError):
            parse("read();")


    def test_read_missing_semicolon(self):
        with self.assertRaises(ParserError):
            parse("read(x)")


    def test_read_missing_closing_parenthesis(self):
        with self.assertRaises(ParserError):
            parse("read(x;")

    def test_write_identifier(self):
        self.assertTrue(parse("write(x);"))


    def test_write_integer(self):
        self.assertTrue(parse("write(10);"))


    def test_write_float(self):
        self.assertTrue(parse("write(3.14);"))


    def test_write_string(self):
        self.assertTrue(parse('write("Hello");'))


    def test_write_arithmetic_expression(self):
        self.assertTrue(parse("write((x + 5) * 2);"))


    def test_write_logical_expression(self):
        self.assertTrue(parse("write(x > 0 and y < 10);"))


    def test_write_missing_parenthesis(self):
        with self.assertRaises(ParserError):
            parse("write x;")


    def test_write_missing_expression(self):
        with self.assertRaises(ParserError):
            parse("write();")


    def test_write_missing_semicolon(self):
        with self.assertRaises(ParserError):
            parse("write(x)")


    def test_write_missing_closing_parenthesis(self):
        with self.assertRaises(ParserError):
            parse("write(x;")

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


    def test_while_with_complex_condition(self):
        self.assertTrue(parse("""
            while ((x > 0) and (y < 10)) {
                x = x - 1;
            }
        """))


    def test_nested_while(self):
        self.assertTrue(parse("""
            while (x < 10) {
                while (y < 5) {
                    y = y + 1;
                }
            }
        """))


    def test_while_missing_parenthesis(self):
        with self.assertRaises(ParserError):
            parse("while x < 10 { int y; }")


    def test_while_missing_block(self):
        with self.assertRaises(ParserError):
            parse("while (x < 10) int y;")


    def test_while_missing_closing_parenthesis(self):
        with self.assertRaises(ParserError):
            parse("while (x < 10 { int y; }")


    def test_while_missing_closing_brace(self):
        with self.assertRaises(ParserError):
            parse("while (x < 10) { int y;")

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
    
if __name__ == "__main__":
    unittest.main(verbosity=2)
