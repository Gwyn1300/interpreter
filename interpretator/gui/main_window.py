
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QSplitter,
    QTabWidget,
    QPlainTextEdit,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QTextEdit,
    QInputDialog,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QTextCursor, QTextFormat

import io
from contextlib import redirect_stdout

from gui.code_editor import CodeEditor
from gui.syntax_highlighter import SyntaxHighlighter
from gui.error_panel import ErrorPanel

from interpreter import Interpreter
from parser.errors import ParserError
from lexer.lexer import LexerError
from debugger.debugger import Debugger


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.current_file = None
        self.interpreter = Interpreter()
        self.debugger = Debugger(
            self.interpreter,
            input_provider=self.request_input
        )

        self.setWindowTitle("Интерпретатор — IDE")
        self.resize(1200, 800)

        self.create_menu()
        self.create_interface()

    def create_menu(self):
        menu_bar = self.menuBar()

        file_menu = menu_bar.addMenu("Файл")

        open_action = file_menu.addAction("Открыть")
        open_action.triggered.connect(self.open_file)

        save_action = file_menu.addAction("Сохранить")
        save_action.triggered.connect(self.save_file)

        save_as_action = file_menu.addAction("Сохранить как")
        save_as_action.triggered.connect(self.save_file_as)

        file_menu.addSeparator()
        file_menu.addAction("Выход", self.close)

        run_menu = menu_bar.addMenu("Запуск")
        run_menu.addAction("Запустить")
        run_menu.addAction("Шаг")
        run_menu.addAction("Продолжить")
        run_menu.addAction("Сбросить")

    def create_interface(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        # Панель управления.
        toolbar_layout = QHBoxLayout()

        self.run_button = QPushButton("▶ Запустить")
        self.step_button = QPushButton("Шаг")
        self.continue_button = QPushButton("Продолжить")
        self.reset_button = QPushButton("Сбросить")

        self.run_button.clicked.connect(self.compile_program)
        self.step_button.clicked.connect(self.step_execution)
        self.continue_button.clicked.connect(self.continue_execution)
        self.reset_button.clicked.connect(self.reset_execution)

        toolbar_layout.addWidget(self.run_button)
        toolbar_layout.addWidget(self.step_button)
        toolbar_layout.addWidget(self.continue_button)
        toolbar_layout.addWidget(self.reset_button)
        toolbar_layout.addStretch()

        main_layout.addLayout(toolbar_layout)

        # Редактор и нижняя панель.
        splitter = QSplitter(Qt.Orientation.Vertical)

        self.editor = CodeEditor()

        self.highlighter = SyntaxHighlighter(
            self.editor.document()
        )

        self.editor.setPlaceholderText(
            "Введите исходный код программы..."
        )

        splitter.addWidget(self.editor)

        # Вкладки отладчика.
        self.debug_tabs = QTabWidget()

        self.poliz_view = QPlainTextEdit()
        self.stack_view = QPlainTextEdit()
        self.variables_view = QPlainTextEdit()
        self.errors_view = ErrorPanel()
        self.output_view = QPlainTextEdit()

        self.poliz_view.setReadOnly(True)
        self.stack_view.setReadOnly(True)
        self.variables_view.setReadOnly(True)
        self.output_view.setReadOnly(True)

        self.errors_view.itemDoubleClicked.connect(
            self.go_to_error
        )

        self.debug_tabs.addTab(self.poliz_view, "ПОЛИЗ")
        self.debug_tabs.addTab(self.stack_view, "Стек")
        self.debug_tabs.addTab(self.variables_view, "Переменные")
        self.debug_tabs.addTab(self.errors_view, "Ошибки")
        self.debug_tabs.addTab(self.output_view, "Результат")

        splitter.addWidget(self.debug_tabs)
        splitter.setSizes([550, 250])

        main_layout.addWidget(splitter)

    def open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Открыть файл",
            "",
            "Файлы исходного кода (*.src *.txt);;Все файлы (*)"
        )

        if not file_path:
            return

        try:
            with open(file_path, "r", encoding="utf-8") as file:
                source = file.read()

            self.editor.setPlainText(source)
            self.current_file = file_path

            self.update_window_title()

        except OSError as error:
            QMessageBox.critical(
                self,
                "Ошибка открытия",
                str(error)
            )

    def save_file(self):
        if self.current_file is None:
            self.save_file_as()
            return

        self.write_file(self.current_file)

    def save_file_as(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить файл",
            "",
            "Файлы исходного кода (*.src);;Текстовые файлы (*.txt);;Все файлы (*)"
        )

        if not file_path:
            return

        self.current_file = file_path
        self.write_file(file_path)

    def write_file(self, file_path):
        try:
            with open(file_path, "w", encoding="utf-8") as file:
                file.write(self.editor.toPlainText())

            self.current_file = file_path
            self.update_window_title()

        except OSError as error:
            QMessageBox.critical(
                self,
                "Ошибка сохранения",
                str(error)
            )

    def update_window_title(self):
        if self.current_file:
            self.setWindowTitle(
                f"Интерпретатор — {self.current_file}"
            )
        else:
            self.setWindowTitle("Интерпретатор — IDE")

    def go_to_error(self, item):
        location = self.errors_view.get_error_location(item)

        line = location["line"]
        column = location["column"]

        if line is None:
            return

        cursor = self.editor.textCursor()
        cursor.movePosition(cursor.MoveOperation.Start)

        for _ in range(line - 1):
            cursor.movePosition(cursor.MoveOperation.Down)

        if column is not None:
            cursor.movePosition(
                cursor.MoveOperation.StartOfLine
            )

            for _ in range(column - 1):
                cursor.movePosition(cursor.MoveOperation.Right)

        self.editor.setTextCursor(cursor)
        self.editor.setFocus()

    def compile_program(self):
        source = self.editor.toPlainText()

        self.errors_view.clear_errors()
        self.poliz_view.clear()
        self.stack_view.clear()
        self.variables_view.clear()
        self.output_view.clear()
        self.editor.highlight_error_line(None)
        self.editor.highlight_execution_line(None)

        try:
            # Подготавливаем программу.
            state = self.debugger.start(source)

            # Отображаем ПОЛИЗ.
            poliz_text = self.interpreter.poliz.dump(
                self.interpreter.identifier_table,
                self.interpreter.constant_table
            )
            self.poliz_view.setPlainText(poliz_text)

            self.update_debug_views(state)

            # Выполняем программу целиком.
            self.run_to_completion()

        except ParserError as error:
            self.errors_view.add_error(
                error.message,
                error.line,
                error.column
            )
            self.editor.highlight_error_line(error.line)
            self.debug_tabs.setCurrentWidget(self.errors_view)

        except LexerError as error:
            self.errors_view.add_error(
                error.message,
                error.line,
                error.column
            )
            self.editor.highlight_error_line(error.line)
            self.debug_tabs.setCurrentWidget(self.errors_view)

        except Exception as error:
            self.highlight_runtime_error()
            self.errors_view.add_error(str(error))
            self.debug_tabs.setCurrentWidget(self.errors_view)

    def update_debug_views(self, state):
        """Обновляет панели отладчика."""

        # Стек.
        stack_lines = []

        for item in state["stack"]:
            if item["kind"] == "variable":
                value = item["value"]

                if value is None:
                    value = "не инициализирована"

                stack_lines.append(
                    f'{item["name"]}: {value} ({item["type"]})'
                )
            else:
                stack_lines.append(
                    f'{item["value"]} ({item["type"]})'
                )

        self.stack_view.setPlainText("\n".join(stack_lines))

        # Переменные.
        variable_lines = []

        for variable in state["variables"]:
            value = variable["value"]

            if value is None:
                value = "не инициализирована"

            variable_lines.append(
                f'{variable["name"]}: {value} '
                f'({variable["type"]})'
            )

        self.variables_view.setPlainText("\n".join(variable_lines))

        self.update_execution_highlight(state)

        # Подсветка текущей инструкции ПОЛИЗа.
        current_entry = state.get("current_entry")

        if current_entry is not None:
            self.highlight_poliz_entry(current_entry["position"])
        else:
            self.highlight_poliz_entry(None)

    def run_to_completion(self):
        output = io.StringIO()

        with redirect_stdout(output):
            state = self.debugger.continue_execution()

        self.output_view.setPlainText(output.getvalue())
        self.update_debug_views(state)

        self.debug_tabs.setCurrentWidget(self.output_view)

    def step_execution(self):
        try:
            # Компилируем программу только при первом нажатии.
            if self.debugger.vm is None:
                source = self.editor.toPlainText()

                self.errors_view.clear_errors()
                self.editor.highlight_error_line(None)
                self.editor.highlight_execution_line(None)
                self.output_view.clear()
                self.stack_view.clear()
                self.variables_view.clear()
                self.poliz_view.clear()

                state = self.debugger.start(source)

                poliz_text = self.interpreter.poliz.dump(
                    self.interpreter.identifier_table,
                    self.interpreter.constant_table
                )
                self.poliz_view.setPlainText(poliz_text)

            # Если программа уже завершилась, ничего не делаем.
            if not self.debugger.is_running():
                return

            # Выполняем один шаг с перехватом вывода.
            output = io.StringIO()

            with redirect_stdout(output):
                state = self.debugger.step()

            # Добавляем полученный вывод в окно результата.
            new_output = output.getvalue()

            if new_output:
                self.output_view.moveCursor(
                    self.output_view.textCursor().MoveOperation.End
                )
                self.output_view.insertPlainText(new_output)

            self.update_debug_views(state)

            # Оставляем открытой вкладку ПОЛИЗ.
            self.debug_tabs.setCurrentWidget(self.poliz_view)

        except ParserError as error:
            self.errors_view.add_error(
                error.message,
                error.line,
                error.column
            )
            self.editor.highlight_error_line(error.line)
            self.debug_tabs.setCurrentWidget(self.errors_view)

        except LexerError as error:
            self.errors_view.add_error(
                error.message,
                error.line,
                error.column
            )
            self.editor.highlight_error_line(error.line)
            self.debug_tabs.setCurrentWidget(self.errors_view)

        except Exception as error:
            self.highlight_runtime_error()
            self.errors_view.add_error(str(error))
            self.debug_tabs.setCurrentWidget(self.errors_view)

    def continue_execution(self):
        try:
            if self.debugger.vm is None:
                self.step_execution()
                return

            output = io.StringIO()

            with redirect_stdout(output):
                state = self.debugger.continue_execution()

            new_output = output.getvalue()

            if new_output:
                self.output_view.moveCursor(
                    self.output_view.textCursor().MoveOperation.End
                )
                self.output_view.insertPlainText(new_output)

            self.update_debug_views(state)

            self.debug_tabs.setCurrentWidget(self.output_view)

        except Exception as error:
            self.highlight_runtime_error()
            self.errors_view.add_error(str(error))
            self.debug_tabs.setCurrentWidget(self.errors_view)

    def reset_execution(self):
        try:
            if self.debugger.source is None:
                return

            self.output_view.clear()
            self.errors_view.clear_errors()
            self.editor.highlight_error_line(None)

            state = self.debugger.reset()

            poliz_text = self.interpreter.poliz.dump(
                self.interpreter.identifier_table,
                self.interpreter.constant_table
            )

            self.poliz_view.setPlainText(poliz_text)

            self.update_debug_views(state)
            self.editor.highlight_execution_line(None)
            self.debug_tabs.setCurrentWidget(self.stack_view)

        except ParserError as error:
            self.errors_view.add_error(
                error.message,
                error.line,
                error.column
            )
            self.editor.highlight_error_line(error.line)
            self.debug_tabs.setCurrentWidget(self.errors_view)

        except LexerError as error:
            self.errors_view.add_error(
                error.message,
                error.line,
                error.column
            )
            self.editor.highlight_error_line(error.line)
            self.debug_tabs.setCurrentWidget(self.errors_view)

        except Exception as error:
            self.errors_view.add_error(str(error))
            self.debug_tabs.setCurrentWidget(self.errors_view)

    def update_execution_highlight(self, state):
        """Подсвечивает строку текущей команды ПОЛИЗа."""

        current_entry = state.get("current_entry")

        if current_entry is None:
            self.editor.highlight_execution_line(None)
            return

        line = current_entry.get("line")
        self.editor.highlight_execution_line(line)

    def highlight_runtime_error(self):
        """Подсвечивает строку, на которой произошла ошибка выполнения."""

        vm = self.debugger.vm

        if vm is None:
            return

        if not (0 <= vm.pos < len(vm.entries)):
            return

        entry = vm.entries[vm.pos]
        line = getattr(entry, "line", None)

        # Убираем жёлтую подсветку выполнения.
        self.editor.highlight_execution_line(None)

        # Подсвечиваем строку ошибки красным.
        if line is not None:
            self.editor.highlight_error_line(line)

    def highlight_poliz_entry(self, position):
        """Подсвечивает текущую инструкцию ПОЛИЗа."""

        selections = []

        if position is not None:
            block = self.poliz_view.document().findBlockByNumber(position)

            if block.isValid():
                selection = QTextEdit.ExtraSelection()

                selection.format.setBackground(QColor("#665c20"))
                selection.format.setProperty(
                    QTextFormat.Property.FullWidthSelection,
                    True
                )

                selection.cursor = QTextCursor(block)
                selections.append(selection)

        self.poliz_view.setExtraSelections(selections)

    def request_input(self, identifier):
        """Запрашивает значение переменной через графический интерфейс."""

        value, accepted = QInputDialog.getText(
            self,
            "Ввод данных",
            f"Введите значение переменной '{identifier.name}' "
            f"({identifier.data_type}):"
        )

        if not accepted:
            raise RuntimeError("Ввод данных отменён пользователем")

        return value
