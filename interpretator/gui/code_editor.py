from PySide6.QtWidgets import QPlainTextEdit, QWidget, QTextEdit
from PySide6.QtGui import QColor, QPainter, QTextFormat
from PySide6.QtCore import Qt, QRect


class LineNumberArea(QWidget):

    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self):
        return self.editor.line_number_area_size()

    def paintEvent(self, event):
        self.editor.line_number_area_paint_event(event)


class CodeEditor(QPlainTextEdit):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.line_number_area = LineNumberArea(self)
        self.execution_line = None
        self.error_line = None

        self.blockCountChanged.connect(
            self.update_line_number_area_width
        )

        self.updateRequest.connect(
            self.update_line_number_area
        )

        self.cursorPositionChanged.connect(
            self.highlight_current_line
        )

        self.update_line_number_area_width()
        self.highlight_current_line()

        self.setStyleSheet("""
            QPlainTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: none;
                font-family: Consolas;
                font-size: 12pt;
                selection-background-color: #264f78;
            }
        """)

    def line_number_area_width(self):
        digits = len(str(max(1, self.blockCount())))
        return 15 + self.fontMetrics().horizontalAdvance("9") * digits

    def line_number_area_size(self):
        return self.line_number_area.sizeHint()

    def update_line_number_area_width(self):
        self.setViewportMargins(
            self.line_number_area_width(), 0, 0, 0
        )

    def update_line_number_area(self, rect, dy):
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update(
                0, rect.y(),
                self.line_number_area.width(),
                rect.height()
            )

        if rect.contains(self.viewport().rect()):
            self.update_line_number_area_width()

    def resizeEvent(self, event):
        super().resizeEvent(event)

        contents_rect = self.contentsRect()

        self.line_number_area.setGeometry(
            QRect(
                contents_rect.left(),
                contents_rect.top(),
                self.line_number_area_width(),
                contents_rect.height()
            )
        )

    def line_number_area_paint_event(self, event):
        painter = QPainter(self.line_number_area)
        painter.fillRect(event.rect(), QColor("#252526"))

        block = self.firstVisibleBlock()
        block_number = block.blockNumber()

        top = int(
            self.blockBoundingGeometry(block)
            .translated(self.contentOffset())
            .top()
        )

        bottom = top + int(self.blockBoundingRect(block).height())

        while block.isValid() and top <= event.rect().bottom():

            if block.isVisible() and bottom >= event.rect().top():
                painter.setPen(QColor("#858585"))

                painter.drawText(
                    0,
                    top,
                    self.line_number_area.width() - 5,
                    self.fontMetrics().height(),
                    Qt.AlignmentFlag.AlignRight,
                    str(block_number + 1)
                )

            block = block.next()
            top = bottom
            bottom = top + int(
                self.blockBoundingRect(block).height()
            )

            block_number += 1

    def highlight_current_line(self):
        self.update_highlights()


    def highlight_execution_line(self, line):
        """Подсвечивает строку текущей инструкции."""
    
        self.execution_line = line
        self.update_highlights()
    
    
    def highlight_error_line(self, line):
        """Подсвечивает строку с ошибкой."""
    
        self.error_line = line
        self.update_highlights()
    
    
    def update_highlights(self):
        """Объединяет все виды подсветки редактора."""
    
        selections = []
    
        # Текущая строка курсора.
        if not self.isReadOnly():
            selection = QTextEdit.ExtraSelection()
            selection.format.setBackground(QColor("#2a2d2e"))
            selection.format.setProperty(
                QTextFormat.Property.FullWidthSelection,
                True
            )
            selection.cursor = self.textCursor()
            selection.cursor.clearSelection()
            selections.append(selection)
    
        # Строка выполнения.
        if self.execution_line is not None:
            self.add_line_selection(
                selections,
                self.execution_line,
                "#665c20"
            )
    
        # Строка ошибки.
        if self.error_line is not None:
            self.add_line_selection(
                selections,
                self.error_line,
                "#702a2a"
            )
    
        self.setExtraSelections(selections)
    
    
    def add_line_selection(self, selections, line, color):
        """Добавляет подсветку указанной строки."""
    
        if line is None or line < 1:
            return
    
        block = self.document().findBlockByNumber(line - 1)
    
        if not block.isValid():
            return
    
        selection = QTextEdit.ExtraSelection()
        selection.format.setBackground(QColor(color))
        selection.format.setProperty(
            QTextFormat.Property.FullWidthSelection,
            True
        )
        selection.cursor = self.textCursor()
        selection.cursor.setPosition(block.position())
        selection.cursor.clearSelection()
    
        selections.append(selection)