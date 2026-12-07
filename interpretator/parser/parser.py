
from lexer.token import TokenType
from parser.errors import ParserError
from poliz.commands import Command
from poliz.generator import PolizGenerator
from poliz.constants import ConstantTable
from identifiers.identifier_table import IdentifierTable
from identifiers.identifier_table import Identifier

OPERATOR_COMMANDS = {
    "+": Command.ADD,
    "-": Command.SUB,
    "*": Command.MUL,
    "/": Command.DIV,

    "and": Command.AND,
    "or": Command.OR,
    "not": Command.NOT,

    "==": Command.CMPE,
    "<>": Command.CMPNE,
    "<": Command.CMPL,
    "<=": Command.CMPLE,
    ">": Command.CMPG,
    ">=": Command.CMPGE,
}

class Parser:

    def __init__(
            self,
            tokens,
            identifier_table=None,
            constant_table=None,
            poliz=None
    ):
        self.tokens = tokens
        self.position = 0

        self.identifier_table = identifier_table
        self.constant_table = constant_table
        self.poliz = poliz

    @property
    def current_token(self):
        return self.tokens[self.position]

    def emit_operator(self, operator):
        if self.poliz is not None:
            self.poliz.write_cmd(
                OPERATOR_COMMANDS[operator]
            )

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

    
    def parse_statement_list(self, stop_lexeme=None):
        while (
            not self.check_type(TokenType.EOF)
            and (
                stop_lexeme is None
                or not self.check_lexeme(stop_lexeme)
            )
        ):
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
        self.expect("if")

        self.expect("(")

        token = self.current_token
        condition_type = self.parse_expression()

        if condition_type != "bool":
            raise ParserError(
                "Условие if должно иметь тип bool",
                token.line,
                token.column
            )

        self.expect(")")

        # Условный переход
        false_jump = None

        if self.poliz is not None:
            self.poliz.write_cmd(Command.JZ)
            false_jump = self.poliz.write_cmd_ptr(-1)

        self.parse_block()

        if self.check_lexeme("else"):
            self.advance()

            # Безусловный переход через ветку else
            end_jump = None

            if self.poliz is not None:
                self.poliz.write_cmd(Command.JMP)
                end_jump = self.poliz.write_cmd_ptr(-1)

                # JZ направляем на начало else
                self.poliz.set_cmd_ptr(
                    false_jump,
                    self.poliz.position
                )

            self.parse_block()

            # JMP направляем за пределы else
            if self.poliz is not None:
                self.poliz.set_cmd_ptr(
                    end_jump,
                    self.poliz.position
                )

        else:
            # Если else отсутствует, JZ направляем за пределы if
            if self.poliz is not None:
                self.poliz.set_cmd_ptr(
                    false_jump,
                    self.poliz.position
                )


    def parse_while_statement(self):
        self.expect("while")

        # Запоминаем начало проверки условия
        loop_start = None

        if self.poliz is not None:
            loop_start = self.poliz.position

        self.expect("(")

        token = self.current_token
        condition_type = self.parse_expression()

        if condition_type != "bool":
            raise ParserError(
                "Условие while должно иметь тип bool",
                token.line,
                token.column
            )

        self.expect(")")

        # Условный переход при ложном условии
        false_jump = None

        if self.poliz is not None:
            self.poliz.write_cmd(Command.JZ)
            false_jump = self.poliz.write_cmd_ptr(-1)

        # Тело цикла
        self.parse_block()

        if self.poliz is not None:
            # Возвращаемся к проверке условия
            self.poliz.write_cmd(Command.JMP)
            self.poliz.write_cmd_ptr(loop_start)

            # Выход из цикла
            self.poliz.set_cmd_ptr(
                false_jump,
                self.poliz.position
            )
    
    def parse_read_statement(self):
        self.expect("read")
        self.expect("(")

        token = self.expect_type(TokenType.IDENTIFIER)

        identifier = None

        if self.identifier_table is not None:
            identifier = self.identifier_table.lookup(token.lexeme)

            if identifier.is_const:
                raise ParserError(
                    f"Нельзя вводить значение в константу '{token.lexeme}'",
                    token.line,
                    token.column
                )

        if self.poliz is not None:
            if identifier is not None:
                self.poliz.write_var(identifier.index)

            self.poliz.write_cmd(Command.READ)

        self.expect(")")
        self.expect(";")

        if identifier is not None:
            identifier.initialized = True

    def parse_write_statement(self):
        self.expect("write")
        self.expect("(")

        self.parse_expression()

        if self.poliz is not None:
            self.poliz.write_cmd(Command.WRITE)

        self.expect(")")
        self.expect(";")
    
    
    def parse_block(self):
        self.expect("{")

        if self.identifier_table is not None:
            self.identifier_table.enter_scope()

        try:
            self.parse_statement_list(stop_lexeme="}")
            self.expect("}")
        finally:
            if self.identifier_table is not None:
                self.identifier_table.exit_scope()

    
    def parse_assignment(self):
        identifier = self.expect_type(TokenType.IDENTIFIER)

        variable = None

        if self.identifier_table is not None:
            variable = self.identifier_table.lookup(identifier.lexeme)

            if variable.is_const:
                raise ParserError(
                    f"Нельзя изменить константу '{identifier.lexeme}'",
                    identifier.line,
                    identifier.column
                )

        if self.poliz is not None:
            self.poliz.write_var(variable.index)

        self.expect("=")

        expression_type = self.parse_expression()

        if (
            variable is not None
            and expression_type is not None
            and variable.data_type != expression_type
            and not (
                variable.data_type == "float"
                and expression_type == "int"
            )
        ):
            raise ParserError(
                f"Несовместимые типы при присваивании: "
                f"{variable.data_type} и {expression_type}",
                identifier.line,
                identifier.column
            )

        if self.poliz is not None:
            self.poliz.write_cmd(Command.SET)

        self.expect(";")

        if variable is not None:
            variable.initialized = True
    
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
        token = self.expect_type(TokenType.IDENTIFIER)
    
        # Добавляем переменную в таблицу идентификаторов
        variable = None
    
        if self.identifier_table is not None:
            variable = Identifier(token.lexeme, variable_type)
            self.identifier_table.insert(variable)
    
        has_initial_value = self.match("=")
    
        if has_initial_value:
            # Записываем переменную в ПОЛИЗ
            if self.poliz is not None and variable is not None:
                self.poliz.write_var(variable.index)
    
            # Разбираем начальное значение и получаем его тип
            expression_type = self.parse_expression()
    
            # Проверяем совместимость типов
            if (
                expression_type is not None
                and expression_type != variable_type
            ):
                raise ParserError(
                    f"Несовместимые типы при инициализации: "
                    f"{variable_type} и {expression_type}",
                    token.line,
                    token.column
                )
    
            # Записываем команду присваивания
            if self.poliz is not None:
                self.poliz.write_cmd(Command.SET)
    
            # Отмечаем переменную как инициализированную
            if variable is not None:
                variable.initialized = True
    
        self.expect(";")
    
    def parse_constant_declaration(self):
        self.expect("const")

        declared_type = None

        if self.current_token.lexeme in ("int", "float", "string"):
            declared_type = self.parse_type()

        token = self.expect_type(TokenType.IDENTIFIER)

        identifier = None

        if self.identifier_table is not None:
            identifier = Identifier(
                token.lexeme,
                declared_type or "const",
                is_const=True
            )
            self.identifier_table.insert(identifier)

        self.expect("=")

        if self.poliz is not None and identifier is not None:
            self.poliz.write_var(identifier.index)

        expression_type = self.parse_expression()

        if declared_type is not None and expression_type != declared_type:
            raise ParserError(
                f"Несовместимые типы при инициализации константы: "
                f"{declared_type} и {expression_type}",
                token.line,
                token.column
            )

        if identifier is not None:
            if declared_type is None:
                identifier.data_type = expression_type

            identifier.initialized = True

        if self.poliz is not None:
            self.poliz.write_cmd(Command.SET)

        self.expect(";")

    def parse_primary(self):
        token = self.current_token

        if token.type == TokenType.IDENTIFIER:
            self.advance()

            if self.identifier_table is not None:
                identifier = self.identifier_table.lookup(token.lexeme)

                if not identifier.initialized:
                    raise ParserError(
                        f"Переменная '{token.lexeme}' не инициализирована",
                        token.line,
                        token.column
                    )

                if self.poliz is not None:
                    self.poliz.write_var(identifier.index)

                return identifier.data_type

            return None

        elif token.type in (
            TokenType.INTEGER,
            TokenType.FLOAT,
            TokenType.STRING
        ):
            self.advance()

            if self.poliz is not None:
                value = token.value

                if value is None:
                    if token.type == TokenType.INTEGER:
                        value = int(token.lexeme)
                    elif token.type == TokenType.FLOAT:
                        value = float(token.lexeme)
                    else:
                        value = token.lexeme[1:-1]

                index = self.constant_table.add(value)
                self.poliz.write_const(index)

            if token.type == TokenType.INTEGER:
                return "int"
            elif token.type == TokenType.FLOAT:
                return "float"
            else:
                return "string"

        elif self.match("("):
            expression_type = self.parse_expression()
            self.expect(")")
            return expression_type

        raise ParserError(
            f"Ожидалось выражение, получено '{token.lexeme}'",
            token.line,
            token.column
        )

    def parse_unary(self):
        if self.check_lexeme("-"):
            token = self.current_token
            self.advance()

            operand_type = self.parse_unary()

            if operand_type not in ("int", "float"):
                raise ParserError(
                    "Унарный минус применим только к числам",
                    token.line,
                    token.column
                )

            if self.poliz is not None:
                self.poliz.write_cmd(Command.NEG)

            return operand_type

        return self.parse_primary()

    def parse_term(self):
        result_type = self.parse_unary()
    
        while self.check_lexeme("*") or self.check_lexeme("/"):
            token = self.current_token
            operator = token.lexeme
            self.advance()
    
            right_type = self.parse_unary()
    
            if result_type is not None and right_type is not None:
                if (
                    result_type != right_type
                    or result_type not in ("int", "float")
                ):
                    raise ParserError(
                        f"Несовместимые типы для операции '{operator}': "
                        f"{result_type} и {right_type}",
                        token.line,
                        token.column
                    )
    
            self.emit_operator(operator)
    
            if result_type is None or right_type is None:
                result_type = None
            elif operator == "/":
                result_type = "float"
    
        return result_type
    
    def parse_additive(self):
        result_type = self.parse_term()

        while self.check_lexeme("+") or self.check_lexeme("-"):
            token = self.current_token
            operator = token.lexeme
            self.advance()

            right_type = self.parse_term()

            if result_type is not None and right_type is not None:
                if (
                    result_type != right_type
                    or result_type not in ("int", "float")
                ):
                    raise ParserError(
                        f"Несовместимые типы для операции '{operator}': "
                        f"{result_type} и {right_type}",
                        token.line,
                        token.column
                    )

            self.emit_operator(operator)

            if result_type is None or right_type is None:
                result_type = None

        return result_type

    def parse_comparison(self):
        result_type = self.parse_additive()

        comparison_operators = (
            "==", "<>", "<", "<=", ">", ">="
        )

        if self.current_token.lexeme in comparison_operators:
            token = self.current_token
            operator = token.lexeme
            self.advance()

            right_type = self.parse_additive()

            if result_type is not None and right_type is not None:
                if result_type != right_type:
                    raise ParserError(
                        f"Несовместимые типы для сравнения: "
                        f"{result_type} и {right_type}",
                        token.line,
                        token.column
                    )

            self.emit_operator(operator)

            return "bool" if result_type is not None and right_type is not None else None

        return result_type

    def parse_not_expression(self):
        if self.check_lexeme("not"):
            token = self.current_token
            self.advance()
    
            operand_type = self.parse_not_expression()
    
            if operand_type is not None and operand_type != "bool":
                raise ParserError(
                    "Операция 'not' применима только к типу bool",
                    token.line,
                    token.column
                )
    
            if self.poliz is not None:
                self.poliz.write_cmd(Command.NOT)
    
            return operand_type
    
        return self.parse_comparison()

    def parse_and_expression(self):
        result_type = self.parse_not_expression()

        while self.check_lexeme("and"):
            token = self.current_token
            self.advance()

            right_type = self.parse_not_expression()

            if result_type is not None and right_type is not None:
                if result_type != "bool" or right_type != "bool":
                    raise ParserError(
                        "Операция 'and' применима только к типу bool",
                        token.line,
                        token.column
                    )

            self.emit_operator("and")

            if result_type is None or right_type is None:
                result_type = None
            else:
                result_type = "bool"

        return result_type

    def parse_expression(self):
        result_type = self.parse_and_expression()

        while self.check_lexeme("or"):
            token = self.current_token
            self.advance()

            right_type = self.parse_and_expression()

            if result_type is not None and right_type is not None:
                if result_type != "bool" or right_type != "bool":
                    raise ParserError(
                        "Операция 'or' применима только к типу bool",
                        token.line,
                        token.column
                    )

            self.emit_operator("or")

            if result_type is None or right_type is None:
                result_type = None
            else:
                result_type = "bool"

        return result_type
    
