import unittest

from lexer.token import Token, TokenType
from parser.parser import Parser
from parser.errors import ParserError


def create_tokens(source_tokens):
    """
    Создаёт список токенов из пар:
    (тип токена, лексема).

    В конец автоматически добавляется EOF.
    """

    tokens = []

    line = 1
    column = 1

    for token_type, lexeme in source_tokens:
        tokens.append(
            Token(
                token_type,
                lexeme,
                line,
                column
            )
        )

        column += len(lexeme) + 1

    tokens.append(
        Token(
            TokenType.EOF,
            "",
            line,
            column
        )
    )

    return tokens


def tokenize_test_source(source):
    """
    Упрощённая токенизация для тестов.

    Не заменяет настоящий Lexer.
    """

    keywords = {
        "int", "float", "string", "const",
        "if", "else", "while",
        "read", "write", "and", "or", "not"
    }

    two_char_operators = {
        ">=", "<=", "==", "<>"
    }

    single_char_operators = {
        "+", "-", "*", "/", ">", "<", "="
    }

    delimiters = {
        ";", ","
    }

    brackets = {
        "(", ")", "{", "}"
    }

    result = []
    i = 0

    while i < len(source):
        char = source[i]

        if char.isspace():
            i += 1
            continue

        # Идентификаторы и ключевые слова
        if char.isalpha() or char == "_":
            start = i
            i += 1

            while i < len(source) and (
                source[i].isalnum() or source[i] == "_"
            ):
                i += 1

            lexeme = source[start:i]

            token_type = (
                TokenType.KEYWORD
                if lexeme in keywords
                else TokenType.IDENTIFIER
            )

            result.append((token_type, lexeme))
            continue

        # Числа
        if char.isdigit():
            start = i
            i += 1

            while i < len(source) and source[i].isdigit():
                i += 1

            if i < len(source) and source[i] == ".":
                i += 1

                while i < len(source) and source[i].isdigit():
                    i += 1

                token_type = TokenType.FLOAT
            else:
                token_type = TokenType.INTEGER

            result.append((token_type, source[start:i]))
            continue

        # Строки
        if char == '"':
            start = i
            i += 1

            while i < len(source) and source[i] != '"':
                i += 1

            if i >= len(source):
                raise ValueError("Незакрытая строка в тесте")

            i += 1

            result.append(
                (TokenType.STRING, source[start:i])
            )
            continue

        # Двухсимвольные операторы
        operator = source[i:i + 2]

        if operator in two_char_operators:
            result.append((TokenType.OPERATOR, operator))
            i += 2
            continue

        # Односимвольные операторы
        if char in single_char_operators:
            result.append((TokenType.OPERATOR, char))
            i += 1
            continue

        # Разделители
        if char in delimiters:
            result.append((TokenType.DELIMITER, char))
            i += 1
            continue

        # Скобки
        if char in brackets:
            result.append((TokenType.BRACKET, char))
            i += 1
            continue

        raise ValueError(f"Неизвестный символ в тесте: {char}")

    return result


def create_parser(source):
    tokens = create_tokens(tokenize_test_source(source))
    return Parser(tokens)


class TestParser(unittest.TestCase):

    # ==========================================
    # 1. Вспомогательные методы
    # ==========================================

    def test_current_token(self):
        parser = create_parser("int x;")

        self.assertEqual(parser.current_token.lexeme, "int")

    def test_advance(self):
        parser = create_parser("int x;")

        parser.advance()

        self.assertEqual(parser.current_token.lexeme, "x")

    def test_check_lexeme(self):
        parser = create_parser("int x;")

        self.assertTrue(parser.check_lexeme("int"))
        self.assertFalse(parser.check_lexeme("float"))

    def test_check_type(self):
        parser = create_parser("int x;")

        self.assertTrue(
            parser.check_type(TokenType.KEYWORD)
        )

    def test_match_success(self):
        parser = create_parser("int x;")

        self.assertTrue(parser.match("int"))
        self.assertEqual(parser.current_token.lexeme, "x")

    def test_match_failure(self):
        parser = create_parser("int x;")

        self.assertFalse(parser.match("float"))
        self.assertEqual(parser.current_token.lexeme, "int")

    def test_expect_success(self):
        parser = create_parser("int x;")

        parser.expect("int")

        self.assertEqual(parser.current_token.lexeme, "x")

    def test_expect_failure(self):
        parser = create_parser("int x;")

        with self.assertRaises(ParserError):
            parser.expect("float")

    def test_expect_type_success(self):
        parser = create_parser("int x;")

        parser.advance()

        token = parser.expect_type(TokenType.IDENTIFIER)

        self.assertEqual(token.lexeme, "x")

    def test_expect_type_failure(self):
        parser = create_parser("int x;")

        with self.assertRaises(ParserError):
            parser.expect_type(TokenType.IDENTIFIER)

    # ==========================================
    # 2. Объявления переменных
    # ==========================================

    def test_integer_declaration(self):
        parser = create_parser("int x;")

        self.assertTrue(parser.parse_program())

    def test_float_declaration(self):
        parser = create_parser("float x;")

        self.assertTrue(parser.parse_program())

    def test_string_declaration(self):
        parser = create_parser("string name;")

        self.assertTrue(parser.parse_program())

    def test_integer_initialization(self):
        parser = create_parser("int x = 10;")

        self.assertTrue(parser.parse_program())

    def test_float_initialization(self):
        parser = create_parser("float x = 10.5;")

        self.assertTrue(parser.parse_program())

    def test_string_initialization(self):
        parser = create_parser('string name = "Alex";')

        self.assertTrue(parser.parse_program())

    def test_declaration_without_identifier(self):
        parser = create_parser("int;")

        with self.assertRaises(ParserError):
            parser.parse_program()

    def test_declaration_with_number_instead_identifier(self):
        parser = create_parser("int 123;")

        with self.assertRaises(ParserError):
            parser.parse_program()

    def test_declaration_without_semicolon(self):
        parser = create_parser("int x")

        with self.assertRaises(ParserError):
            parser.parse_program()

    def test_initialization_without_expression(self):
        parser = create_parser("int x = ;")

        with self.assertRaises(ParserError):
            parser.parse_program()

    # ==========================================
    # 3. Объявления констант
    # ==========================================

    def test_integer_constant(self):
        parser = create_parser("const MAX = 100;")

        self.assertTrue(parser.parse_program())

    def test_float_constant(self):
        parser = create_parser("const PI = 3.14;")

        self.assertTrue(parser.parse_program())

    def test_string_constant(self):
        parser = create_parser('const NAME = "Alex";')

        self.assertTrue(parser.parse_program())

    def test_constant_without_identifier(self):
        parser = create_parser("const = 100;")

        with self.assertRaises(ParserError):
            parser.parse_program()

    def test_constant_without_assignment(self):
        parser = create_parser("const MAX 100;")

        with self.assertRaises(ParserError):
            parser.parse_program()

    def test_constant_without_value(self):
        parser = create_parser("const MAX = ;")

        with self.assertRaises(ParserError):
            parser.parse_program()

    # ==========================================
    # 4. Простые выражения
    # ==========================================

    def test_integer_literal(self):
        parser = create_parser("int x = 123;")

        self.assertTrue(parser.parse_program())

    def test_float_literal(self):
        parser = create_parser("float x = 3.14;")

        self.assertTrue(parser.parse_program())

    def test_string_literal(self):
        parser = create_parser('string x = "Hello";')

        self.assertTrue(parser.parse_program())

    def test_identifier_expression(self):
        parser = create_parser("int x = variable;")

        self.assertTrue(parser.parse_program())

    def test_parenthesized_expression(self):
        parser = create_parser("int x = (10);")

        self.assertTrue(parser.parse_program())

    def test_missing_closing_parenthesis(self):
        parser = create_parser("int x = (10;")

        with self.assertRaises(ParserError):
            parser.parse_program()

    # ==========================================
    # 5. Унарные операции
    # ==========================================

    def test_unary_minus(self):
        parser = create_parser("int x = -10;")

        self.assertTrue(parser.parse_program())

    def test_multiple_unary_minus(self):
        parser = create_parser("int x = --10;")

        self.assertTrue(parser.parse_program())

    def test_unary_minus_with_parentheses(self):
        parser = create_parser("int x = -(10 + 5);")

        self.assertTrue(parser.parse_program())

    # ==========================================
    # 6. Арифметические операции
    # ==========================================

    def test_addition(self):
        parser = create_parser("int x = 10 + 5;")

        self.assertTrue(parser.parse_program())

    def test_subtraction(self):
        parser = create_parser("int x = 10 - 5;")

        self.assertTrue(parser.parse_program())

    def test_multiplication(self):
        parser = create_parser("int x = 10 * 5;")

        self.assertTrue(parser.parse_program())

    def test_division(self):
        parser = create_parser("float x = 10 / 5;")

        self.assertTrue(parser.parse_program())

    def test_multiple_arithmetic_operations(self):
        parser = create_parser(
            "int x = 10 + 5 * 2 - 3 / 1;"
        )

        self.assertTrue(parser.parse_program())

    def test_arithmetic_with_parentheses(self):
        parser = create_parser(
            "int x = (10 + 5) * 2;"
        )

        self.assertTrue(parser.parse_program())

    def test_missing_right_operand(self):
        parser = create_parser("int x = 10 + ;")

        with self.assertRaises(ParserError):
            parser.parse_program()

    # ==========================================
    # 7. Операции сравнения
    # ==========================================

    def test_greater(self):
        parser = create_parser("int x = 10 > 5;")

        self.assertTrue(parser.parse_program())

    def test_less(self):
        parser = create_parser("int x = 10 < 5;")

        self.assertTrue(parser.parse_program())

    def test_greater_equal(self):
        parser = create_parser("int x = 10 >= 5;")

        self.assertTrue(parser.parse_program())

    def test_less_equal(self):
        parser = create_parser("int x = 10 <= 5;")

        self.assertTrue(parser.parse_program())

    def test_equal(self):
        parser = create_parser("int x = 10 == 5;")

        self.assertTrue(parser.parse_program())

    def test_not_equal(self):
        parser = create_parser("int x = 10 <> 5;")

        self.assertTrue(parser.parse_program())

    def test_comparison_with_arithmetic(self):
        parser = create_parser(
            "int x = 10 + 5 * 2 >= 20;"
        )

        self.assertTrue(parser.parse_program())

    def test_chained_comparison(self):
        parser = create_parser(
            "int x = 10 < 20 < 30;"
        )

        with self.assertRaises(ParserError):
            parser.parse_program()

    # ==========================================
    # 8. Логические операции
    # ==========================================

    def test_not_expression(self):
        parser = create_parser(
            "int x = not 10 == 5;"
        )

        self.assertTrue(parser.parse_program())

    def test_multiple_not(self):
        parser = create_parser(
            "int x = not not 10 == 5;"
        )

        self.assertTrue(parser.parse_program())

    def test_and_expression(self):
        parser = create_parser(
            "int x = 10 > 5 and 20 < 30;"
        )

        self.assertTrue(parser.parse_program())

    def test_or_expression(self):
        parser = create_parser(
            "int x = 10 > 5 or 20 < 30;"
        )

        self.assertTrue(parser.parse_program())

    def test_and_or_expression(self):
        parser = create_parser(
            "int x = 10 > 5 and 20 < 30 or 5 == 5;"
        )

        self.assertTrue(parser.parse_program())

    def test_complex_logical_expression(self):
        parser = create_parser(
            "int x = not (10 == 5) and "
            "(20 > 10 or 3 < 1);"
        )

        self.assertTrue(parser.parse_program())

    # ==========================================
    # 9. Проверка всего выражения
    # ==========================================

    def test_complex_expression(self):
        parser = create_parser(
            "int result = "
            "(10 + 5) * 2 - 3 / 1 >= 20 "
            "and not 5 == 10 or 3 < 7;"
        )

        self.assertTrue(parser.parse_program())

    def test_empty_expression(self):
        parser = create_parser("int x = ;")

        with self.assertRaises(ParserError):
            parser.parse_program()

    # ==========================================
    # 10. Проверка нескольких инструкций
    # ==========================================

    def test_multiple_declarations(self):
        parser = create_parser(
            """
            int x = 10;
            float y = 3.14;
            string name = "Alex";
            const MAX = 100;
            """
        )

        self.assertTrue(parser.parse_program())

    def test_empty_program(self):
        parser = create_parser("")

        self.assertTrue(parser.parse_program())

    def test_unexpected_token(self):
        parser = create_parser("123;")

        with self.assertRaises(ParserError):
            parser.parse_program()


if __name__ == "__main__":
    unittest.main(verbosity=2)
