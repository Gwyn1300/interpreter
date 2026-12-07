
import re

from PySide6.QtGui import (
    QSyntaxHighlighter,
    QTextCharFormat,
    QColor,
    QFont,
)


class SyntaxHighlighter(QSyntaxHighlighter):

    def __init__(self, document):
        super().__init__(document)

        self.rules = []

        # Ключевые слова
        keyword_format = self.create_format(
            "#569CD6",
            bold=True
        )

        keywords = [
            "if",
            "else",
            "while",
            "const",
            "int",
            "float",
            "string",
            "read",
            "write",
        ]

        for keyword in keywords:
            pattern = rf"\b{keyword}\b"
            self.rules.append((re.compile(pattern), keyword_format))

        # Логические операторы
        logical_format = self.create_format(
            "#C586C0",
            bold=True
        )

        for operator in ["and", "or", "not"]:
            pattern = rf"\b{operator}\b"
            self.rules.append(
                (re.compile(pattern), logical_format)
            )

        # Целые и вещественные числа
        number_format = self.create_format("#B5CEA8")

        number_pattern = re.compile(
            r"\b\d+(?:\.\d+)?\b"
        )

        self.rules.append((number_pattern, number_format))

        # Строковые литералы
        string_format = self.create_format("#CE9178")

        string_pattern = re.compile(
            r'"(?:[^"\\]|\\.)*"'
        )

        self.rules.append((string_pattern, string_format))

        # Операторы
        operator_format = self.create_format("#D4D4D4")

        operator_pattern = re.compile(
            r"==|!=|<=|>=|[+\-*/=<>]"
        )

        self.rules.append((operator_pattern, operator_format))

        # Разделители
        punctuation_format = self.create_format("#DCDCAA")

        punctuation_pattern = re.compile(
            r"[{}();,]"
        )

        self.rules.append(
            (punctuation_pattern, punctuation_format)
        )

    @staticmethod
    def create_format(color, bold=False):
        text_format = QTextCharFormat()
        text_format.setForeground(QColor(color))

        if bold:
            text_format.setFontWeight(QFont.Weight.Bold)

        return text_format

    def highlightBlock(self, text):
        for pattern, text_format in self.rules:
            for match in pattern.finditer(text):
                start = match.start()
                length = match.end() - match.start()

                self.setFormat(start, length, text_format)
