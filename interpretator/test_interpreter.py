
import io
import unittest

from contextlib import redirect_stdout
from unittest.mock import patch

from interpreter import Interpreter
from parser.errors import ParserError
from identifiers.identifier_table import (
    DuplicateIdentifierError,
    UndefinedIdentifierError,
)


class TestInterpreter(unittest.TestCase):

    def run_program(self, source, input_data=""):
        """Запускает программу и возвращает перехваченный вывод."""

        interpreter = Interpreter()
        output = io.StringIO()
        input_values = iter(input_data.splitlines())

        with (
            redirect_stdout(output),
            patch(
                "builtins.input",
                side_effect=lambda: next(input_values)
            )
        ):
            interpreter.run(source)

        return output.getvalue().strip()

    # Арифметические операции

    def test_arithmetic(self):
        source = """
        int a;
        a = 10 + 5;
        write(a);
        """
        self.assertEqual(self.run_program(source), "15")

    def test_unary_minus(self):
        source = """
        int a;
        a = -10;
        write(a);
        """
        self.assertEqual(self.run_program(source), "-10")

    def test_arithmetic_priority(self):
        source = """
        int a;
        a = 2 + 3 * 4;
        write(a);
        """
        self.assertEqual(self.run_program(source), "14")

    def test_parentheses(self):
        source = """
        int a;
        a = (2 + 3) * 4;
        write(a);
        """
        self.assertEqual(self.run_program(source), "20")

    def test_division(self):
        source = """
        float a;
        a = 8 / 2;
        write(a);
        """
        self.assertEqual(self.run_program(source), "4.0")

    # Сравнения и логические операции

    def test_comparison(self):
        source = """
        int a;
        a = 10;
        if (a > 5) {
            write(1);
        }
        """
        self.assertEqual(self.run_program(source), "1")

    def test_logical_operations(self):
        source = """
        if ((1 == 1) and (2 == 2)) {
            write(1);
        }
        """
        self.assertEqual(self.run_program(source), "1")

    def test_logical_or(self):
        source = """
        if ((1 == 2) or (2 == 2)) {
            write(1);
        }
        """
        self.assertEqual(self.run_program(source), "1")

    def test_logical_not(self):
        source = """
        if (not (1 == 2)) {
            write(1);
        }
        """
        self.assertEqual(self.run_program(source), "1")

    # Условные операторы и циклы

    def test_if_else_true(self):
        source = """
        int a;
        a = 10;

        if (a > 5) {
            write(1);
        } else {
            write(0);
        }
        """
        self.assertEqual(self.run_program(source), "1")

    def test_if_else_false(self):
        source = """
        int a;
        a = 2;

        if (a > 5) {
            write(1);
        } else {
            write(0);
        }
        """
        self.assertEqual(self.run_program(source), "0")

    def test_while(self):
        source = """
        int a;
        a = 0;

        while (a < 3) {
            write(a);
            a = a + 1;
        }
        """
        self.assertEqual(
            self.run_program(source),
            "0\n1\n2"
        )

    # Ввод и вывод

    def test_read(self):
        source = """
        int a;
        read(a);
        write(a);
        """
        self.assertEqual(
            self.run_program(source, "42"),
            "42"
        )

    def test_string_output(self):
        source = """
        string a;
        a = "Hello";
        write(a);
        """
        self.assertEqual(
            self.run_program(source),
            "Hello"
        )


class TestInterpreterErrors(unittest.TestCase):

    def compile_program(self, source):
        """Пытается скомпилировать программу."""

        interpreter = Interpreter()
        interpreter.compile(source)

    def test_undefined_identifier(self):
        source = """
        a = 10;
        """
        with self.assertRaises(UndefinedIdentifierError):
            self.compile_program(source)

    def test_duplicate_identifier(self):
        source = """
        int a;
        int a;
        """
        with self.assertRaises(DuplicateIdentifierError):
            self.compile_program(source)

    def test_assignment_to_constant(self):
        source = """
        const int a = 10;
        a = 20;
        """
        with self.assertRaises(ParserError):
            self.compile_program(source)

    def test_float_to_int_assignment(self):
        source = """
        int a;
        a = 5.5;
        """
        with self.assertRaises(ParserError):
            self.compile_program(source)

    def test_incompatible_string_assignment(self):
        source = """
        string a;
        a = 10;
        """
        with self.assertRaises(ParserError):
            self.compile_program(source)

    def test_uninitialized_variable(self):
        source = """
        int a;
        write(a);
        """
        with self.assertRaises(ParserError):
            self.compile_program(source)


    def test_int_division_assignment(self):
        source = """
        int a;
        a = 8 / 2;
        """
        with self.assertRaises(ParserError):
            self.compile_program(source)


    def test_int_float_addition(self):
        source = """
        float a;
        a = 5 + 2.0;
        """
        with self.assertRaises(ParserError):
            self.compile_program(source)
    
    
    def test_int_float_subtraction(self):
        source = """
        float a;
        a = 5 - 2.0;
        """
        with self.assertRaises(ParserError):
            self.compile_program(source)
    
    
    def test_int_float_multiplication(self):
        source = """
        float a;
        a = 5 * 2.0;
        """
        with self.assertRaises(ParserError):
            self.compile_program(source)
    
    
    def test_int_float_division(self):
        source = """
        float a;
        a = 5 / 2.0;
        """
        with self.assertRaises(ParserError):
            self.compile_program(source)

if __name__ == "__main__":
    unittest.main(verbosity=2)
