class ParserError(Exception):
    def __init__(self, message, line, column):
        self.message = message
        self.line = line
        self.column = column

        super().__init__(
            f"Синтаксическая ошибка: {message} "
            f"(строка {line}, столбец {column})"
        )