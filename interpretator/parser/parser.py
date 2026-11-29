
from lexer.token import TokenType
from parser.errors import ParserError


class Parser:

    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    @property
    def current_token(self):
        return self.tokens[self.position]

    def advance(self):
        """Переход к следующему токену."""
        if self.current_token.type != TokenType.EOF:
            self.position += 1

    def check_lexeme(self, lexeme):
        """Проверяет лексему текущего токена."""
        return self.current_token.lexeme == lexeme

    def check_type(self, token_type):
        """Проверяет тип текущего токена."""
        return self.current_token.type == token_type

    def match(self, lexeme):
        """
        Если текущая лексема совпадает с ожидаемой,
        переходит к следующему токену и возвращает True.
        Иначе возвращает False.
        """
        if self.check_lexeme(lexeme):
            self.advance()
            return True

        return False

    def expect(self, lexeme):
        """
        Проверяет обязательную лексему.
        Если её нет — генерирует синтаксическую ошибку.
        """
        if self.check_lexeme(lexeme):
            self.advance()
            return

        token = self.current_token

        raise ParserError(
            f"Ожидалось '{lexeme}', получено '{token.lexeme}'",
            token.line,
            token.column
        )

    
    def parse_program(self):
        self.parse_statement_list()

        if not self.check_type(TokenType.EOF):
            token = self.current_token

            raise ParserError(
                f"Неожиданный токен '{token.lexeme}' после завершения программы",
                token.line,
                token.column
            )

        return True

    def parse_statement_list(self):
        while not self.check_type(TokenType.EOF):
            previous_position = self.position

            self.parse_statement()

            if self.position == previous_position:
                token = self.current_token

                raise ParserError(
                    "Парсер не смог перейти к следующей инструкции",
                    token.line,
                    token.column
                )

    
    def parse_statement(self):
        token = self.current_token

        # Объявление переменной
        if token.lexeme in ("int", "float", "string", "const"):
            self.parse_declaration()
        
        # Условный оператор
        elif token.lexeme == "if":
            self.parse_if_statement()

        # Цикл
        elif token.lexeme == "while":
            self.parse_while_statement()

        # Ввод
        elif token.lexeme == "read":
            self.parse_read_statement()

        # Вывод
        elif token.lexeme == "write":
            self.parse_write_statement()

        # Блок
        elif token.lexeme == "{":
            self.parse_block()

        # Присваивание
        elif token.type == TokenType.IDENTIFIER:
            self.parse_assignment()

        else:
            raise ParserError(
                f"Неизвестная инструкция: '{token.lexeme}'",
                token.line,
                token.column
            )
    
    def parse_declaration(self):
        if self.check_lexeme("const"):
            self.parse_constant_declaration()
        else:
            self.parse_variable_declaration()


    def parse_if_statement(self):
        print("Выбран if")
        self.advance()

    def parse_while_statement(self):
        print("Выбран while")
        self.advance()
    
    def parse_read_statement(self):
        print("Выбран read")
        self.advance()
    
    def parse_write_statement(self):
        print("Выбран write")
        self.advance()
    
    def parse_block(self):
        print("Выбран блок")
        self.advance()
    
    def parse_assignment(self):
        print("Выбрано присваивание")
        self.advance()
    
    def expect_type(self, token_type):
        if self.check_type(token_type):
            token = self.current_token
            self.advance()
            return token

        token = self.current_token

        raise ParserError(
            f"Ожидался токен типа {token_type.name}, "
            f"получен {token.type.name} ('{token.lexeme}')",
            token.line,
            token.column
        )

    def parse_type(self):
        token = self.current_token

        if token.lexeme not in ("int", "float", "string"):
            raise ParserError(
                f"Неизвестный тип данных: '{token.lexeme}'",
                token.line,
                token.column
            )

        self.advance()
        return token.lexeme

    def parse_variable_declaration(self):
        variable_type = self.parse_type()

        identifier = self.expect_type(TokenType.IDENTIFIER)

        has_initial_value = self.match("=")

        if has_initial_value:
            self.parse_expression()

        self.expect(";")

    def parse_constant_declaration(self):
        self.expect("const")

        identifier = self.expect_type(TokenType.IDENTIFIER)

        self.expect("=")

        self.parse_expression()

        self.expect(";")

    def parse_primary(self):
        token = self.current_token

        # Идентификатор
        if token.type == TokenType.IDENTIFIER:
            self.advance()
            return

        # Целое число
        elif token.type == TokenType.INTEGER:
            self.advance()
            return

        # Вещественное число
        elif token.type == TokenType.FLOAT:
            self.advance()
            return

        # Строка
        elif token.type == TokenType.STRING:
            self.advance()
            return

        # Выражение в скобках
        elif self.match("("):
            self.parse_expression()
            self.expect(")")
            return

        raise ParserError(
            f"Ожидалось выражение, получено '{token.lexeme}'",
            token.line,
            token.column
    )

    def parse_unary(self):
        if self.match("-"):
            self.parse_unary()
        else:
            self.parse_primary()

    def parse_term(self):
        self.parse_unary()

        while self.check_lexeme("*") or self.check_lexeme("/"):
            operator = self.current_token.lexeme
            self.advance()

            self.parse_unary()

    def parse_additive(self):
        self.parse_term()

        while self.check_lexeme("+") or self.check_lexeme("-"):
            operator = self.current_token.lexeme
            self.advance()

            self.parse_term()

    def parse_comparison(self):
        self.parse_additive()

        comparison_operators = (">", "<", ">=", "<=", "==", "<>")

        if self.current_token.lexeme in comparison_operators:
            self.advance()
            self.parse_additive()

    def parse_not_expression(self):
        if self.match("not"):
            self.parse_not_expression()
        else:
            self.parse_comparison()

    def parse_and_expression(self):
        self.parse_not_expression()

        while self.match("and"):
            self.parse_not_expression()

    def parse_expression(self):
        self.parse_and_expression()
    
        while self.match("or"):
            self.parse_and_expression()
    
