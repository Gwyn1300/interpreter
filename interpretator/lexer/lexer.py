from lexer.token import Token, TokenType

from lexer.automata.identifier_automaton import IdentifierAutomaton
from lexer.automata.number_automaton import NumberAutomaton
from lexer.automata.string_automaton import StringAutomaton
from lexer.automata.operator_automaton import OperatorAutomaton
from lexer.automata.delimiter_automaton import DelimiterAutomaton
from lexer.automata.comment_automaton import CommentAutomaton

from lexer.language_definitions import KEYWORDS, SPECIAL_SYMBOLS


class LexerError(Exception):
    pass


class Lexer:

    def __init__(self, source: str):
        self.source = source
        self.position = 0

        # Создаём экземпляры автоматов
        self.identifier = IdentifierAutomaton()
        self.number = NumberAutomaton()
        self.string = StringAutomaton()
        self.operator = OperatorAutomaton()
        self.delimiter = DelimiterAutomaton()
        self.comment = CommentAutomaton()

        self.tokens = []

    def current_char(self):
        if self.position < len(self.source):
            return self.source[self.position]

        return None

    def get_line_column(self, position):
        line = self.source.count('\n', 0, position) + 1

        last_newline = self.source.rfind('\n', 0, position)

        column = position - last_newline

        return line, column

    def skip_whitespace(self):
        while (
            self.position < len(self.source)
            and self.source[self.position].isspace()
        ):
            self.position += 1

    def add_token(self, token_type, lexeme, value=None, start=None):
        if start is None:
            start = self.position

        line, column = self.get_line_column(start)

        self.tokens.append(
            Token(
                type=token_type,
                lexeme=lexeme,
                line=line,
                column=column,
                value=value
            )
        )

    def tokenize(self):

        while self.position < len(self.source):

            # Пропускаем пробелы и переносы строк
            self.skip_whitespace()

            if self.position >= len(self.source):
                break

            start = self.position
            char = self.current_char()

            # 1. Комментарии
            if char == '/':
                result = self.comment.process(
                    self.source,
                    self.position
                )

                if result.error:
                    line, column = self.get_line_column(start)
                    raise LexerError(
                        f"Ошибка комментария в строке {line}, "
                        f"столбце {column}: {result.error}"
                    )

                if result.accepted:
                    self.position = result.end_position
                    continue

            # 2. Строки
            if char == '"':
                result = self.string.process(
                    self.source,
                    self.position
                )

                if not result.accepted:
                    line, column = self.get_line_column(start)
                    raise LexerError(
                        f"Некорректная строка: "
                        f"строка {line}, столбец {column}"
                    )

                self.add_token(
                    TokenType.STRING,
                    result.lexeme,
                    result.value,
                    start
                )

                self.position = result.end_position
                continue

            # 3. Числа
            if '0' <= char <= '9':
                result = self.number.process(
                    self.source,
                    self.position
                )

                if not result.accepted:
                    line, column = self.get_line_column(start)
                    raise LexerError(
                        f"Некорректное число: "
                        f"строка {line}, столбец {column}"
                    )

                self.add_token(
                    TokenType[result.token_type],
                    result.lexeme,
                    result.value,
                    start
                )

                self.position = result.end_position
                continue

            # 4. Идентификаторы и ключевые слова
            if (
                ('a' <= char <= 'z')
                or ('A' <= char <= 'Z')
                or char == '_'
            ):
                result = self.identifier.process(
                    self.source,
                    self.position
                )

                if not result.accepted:
                    line, column = self.get_line_column(start)
                    raise LexerError(
                        f"Некорректный идентификатор: "
                        f"строка {line}, столбец {column}"
                    )

                if result.lexeme in KEYWORDS:
                    token_type = TokenType.KEYWORD
                else:
                    token_type = TokenType.IDENTIFIER

                self.add_token(
                    token_type,
                    result.lexeme,
                    result.lexeme,
                    start
                )

                self.position = result.end_position
                continue

            # 5. Операторы
            result = self.operator.process(
                self.source,
                self.position
            )

            if result.accepted:
                self.add_token(
                    TokenType.OPERATOR,
                    result.lexeme,
                    result.lexeme,
                    start
                )

                self.position = result.end_position
                continue

            # 6. Разделители и скобки
            result = self.delimiter.process(
                self.source,
                self.position
            )

            if result.accepted:
                self.add_token(
                    TokenType.DELIMITER,
                    result.lexeme,
                    result.lexeme,
                    start
                )

                self.position = result.end_position
                continue

            # Если ни один автомат не распознал символ
            line, column = self.get_line_column(start)

            raise LexerError(
                f"Неизвестный символ '{char}': "
                f"строка {line}, столбец {column}"
            )

        # Добавляем токен конца файла
        line, column = self.get_line_column(self.position)

        self.tokens.append(
            Token(
                type=TokenType.EOF,
                lexeme="",
                line=line,
                column=column
            )
        )

        return self.tokens
