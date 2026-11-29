
from enum import Enum, auto
from dataclasses import dataclass
from typing import Optional, Union


class TokenType(Enum):
    KEYWORD = auto()
    IDENTIFIER = auto()

    INTEGER = auto()
    FLOAT = auto()
    STRING = auto()

    OPERATOR = auto()
    DELIMITER = auto()
    BRACKET = auto()

    EOF = auto()


@dataclass
class Token:
    type: TokenType
    lexeme: str
    line: int
    column: int
    value: Optional[Union[int, float, str]] = None


'''
1. Enum

Позволяет ограничить набор допустимых типов токенов. Вместо произвольных строк мы будем использовать TokenType.INTEGER, TokenType.IDENTIFIER и т. д.

2. auto()

Автоматически назначает значения элементам перечисления. Нам не требуется вручную задавать числовые идентификаторы.

3. dataclass

Автоматически создаёт конструктор и некоторые другие стандартные методы класса.

4. Optional[Union[int, float, str]]

Означает, что value может содержать целое число, вещественное число, строку или None.
'''