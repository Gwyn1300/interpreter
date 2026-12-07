
from lexer.lexer import Lexer
from parser.parser import Parser
from identifiers.identifier_table import IdentifierTable
from poliz.constants import ConstantTable
from poliz.generator import PolizGenerator
from vm.virtual_machine import VirtualMachine


class Interpreter:
    def __init__(self):
        self.lexer = None
        self.parser = None
        self.vm = None

        self.tokens = None
        self.identifier_table = None
        self.constant_table = None
        self.poliz = None

    def compile(self, source: str):
        """Выполняет лексический и синтаксический анализ,
        проверяет семантику и генерирует ПОЛИЗ."""

        # Создаём новые компоненты для каждой компиляции.
        self.lexer = Lexer(source)
        self.identifier_table = IdentifierTable()
        self.constant_table = ConstantTable()
        self.poliz = PolizGenerator()

        # Лексический анализ.
        self.tokens = self.lexer.tokenize()

        # Синтаксический и семантический анализ,
        # генерация ПОЛИЗа.
        self.parser = Parser(
            tokens=self.tokens,
            identifier_table=self.identifier_table,
            constant_table=self.constant_table,
            poliz=self.poliz
        )

        self.parser.parse_program()

        # Получаем готовый ПОЛИЗ.
        return self.poliz.get_entries()

    def run(self, source: str):
        """Компилирует и выполняет исходную программу."""

        entries = self.compile(source)

        self.vm = VirtualMachine(
            entries=entries,
            identifier_table=self.identifier_table,
            constant_table=self.constant_table
        )

        return self.vm.execute()
