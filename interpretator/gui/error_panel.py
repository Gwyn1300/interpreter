
from PySide6.QtWidgets import QListWidget, QListWidgetItem
from PySide6.QtCore import Qt


class ErrorPanel(QListWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setAlternatingRowColors(True)
        self.setToolTip("Ошибки компиляции")

    def add_error(self, message, line=None, column=None):
        if line is not None and column is not None:
            text = f"Строка {line}, столбец {column}: {message}"
        elif line is not None:
            text = f"Строка {line}: {message}"
        else:
            text = message

        item = QListWidgetItem(text)

        item.setData(
            Qt.ItemDataRole.UserRole,
            {
                "line": line,
                "column": column,
            }
        )

        self.addItem(item)

    def clear_errors(self):
        self.clear()

    def get_error_location(self, item):
        return item.data(Qt.ItemDataRole.UserRole)
