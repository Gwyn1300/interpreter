from poliz.entries import EntryType, PostfixEntry
from poliz.commands import Command
from poliz.constants import ConstantTable
from identifiers.identifier_table import Identifier, IdentifierTable

class VirtualMachine:

    def __init__(
        self,
        entries: list[PostfixEntry],
        identifier_table: IdentifierTable,
        constant_table: ConstantTable,
        input_provider=None,
    ):
        self.entries = entries
        self.identifier_table = identifier_table
        self.constant_table = constant_table
        self.initialized_constants = set()

        self.pos = 0
        self.stack = []

        self.input_provider = input_provider

    def push_val(self, value):
        """Помещает вычисленное значение в стек."""
        self.stack.append(value)

    def pop_val(self):
        """Извлекает значение с вершины стека."""
        if not self.stack:
            raise RuntimeError("Стек виртуальной машины пуст")

        return self.stack.pop()

    def push_elm(self, entry: PostfixEntry):
        """Помещает операнд ПОЛИЗа в стек."""

        if entry.type == EntryType.VAR:
            identifier = self.identifier_table.get_by_index(
                entry.index
            )
            self.stack.append(identifier)

        elif entry.type == EntryType.CONST:
            value = self.constant_table.get(entry.index)
            self.push_val(value)

        elif entry.type == EntryType.CMD_PTR:
            self.push_val(entry.index)

        else:
            raise RuntimeError(
                f"Невозможно поместить элемент {entry.type} в стек"
            )

    def set_var_and_pop(self):
        """Присваивает значение переменной."""
        value = self.resolve_value(self.pop_val())
        identifier = self.pop_val()

        if not isinstance(identifier, Identifier):
            raise RuntimeError(
                "На вершине стека отсутствует ссылка на переменную"
            )

        if identifier.is_const:
            if identifier.index in self.initialized_constants:
                raise RuntimeError(
                    f"Нельзя изменить константу '{identifier.name}'"
        )

            self.initialized_constants.add(identifier.index)

        identifier.value = value
        identifier.initialized = True

    def execute_set(self):
        """Выполняет команду SET."""
        self.set_var_and_pop()

    def execute_add(self):
        """Складывает два значения со стека."""
        right = self.resolve_value(self.pop_val())
        left = self.resolve_value(self.pop_val())
        self.push_val(left + right)
    
    def execute_sub(self):
        """Вычитает правый операнд из левого."""
        right = self.resolve_value(self.pop_val())
        left = self.resolve_value(self.pop_val())
        self.push_val(left - right)

    def execute_mul(self):
        """Умножает два значения со стека."""
        right = self.resolve_value(self.pop_val())
        left = self.resolve_value(self.pop_val())
        self.push_val(left * right)
    
    def execute_div(self):
        """Делит левый операнд на правый."""
        right = self.resolve_value(self.pop_val())
        left = self.resolve_value(self.pop_val())

        if right == 0:
            raise RuntimeError("Деление на ноль")

        self.push_val(left / right)

    def execute_and(self):
        """Выполняет логическое И."""
        right = self.resolve_value(self.pop_val())
        left = self.resolve_value(self.pop_val())
        self.push_val(bool(left and right))

    def execute_or(self):
        """Выполняет логическое ИЛИ."""
        right = self.resolve_value(self.pop_val())
        left = self.resolve_value(self.pop_val())
        self.push_val(bool(left or right))

    def execute_not(self):
        """Выполняет логическое НЕ."""
        value = self.resolve_value(self.pop_val())
        self.push_val(not value)

    def execute_cmpe(self):
        """Проверяет равенство двух значений."""
        right = self.resolve_value(self.pop_val())
        left = self.resolve_value(self.pop_val())
        self.push_val(left == right)

    def execute_cmpne(self):
        """Проверяет неравенство двух значений."""
        right = self.resolve_value(self.pop_val())
        left = self.resolve_value(self.pop_val())
        self.push_val(left != right)


    def execute_cmpl(self):
        """Проверяет, меньше ли левое значение правого."""
        right = self.resolve_value(self.pop_val())
        left = self.resolve_value(self.pop_val())
        self.push_val(left < right)


    def execute_cmple(self):
        """Проверяет, меньше ли или равно левое значение правому."""
        right = self.resolve_value(self.pop_val())
        left = self.resolve_value(self.pop_val())
        self.push_val(left <= right)


    def execute_cmpg(self):
        """Проверяет, больше ли левое значение правого."""
        right = self.resolve_value(self.pop_val())
        left = self.resolve_value(self.pop_val())
        self.push_val(left > right)


    def execute_cmpge(self):
        """Проверяет, больше ли или равно левое значение правому."""
        right = self.resolve_value(self.pop_val())
        left = self.resolve_value(self.pop_val())
        self.push_val(left >= right)

    def execute_jmp(self):
        """Выполняет безусловный переход."""
        if self.pos + 1 >= len(self.entries):
            raise RuntimeError("Отсутствует адрес перехода JMP")

        pointer_entry = self.entries[self.pos + 1]

        if pointer_entry.type != EntryType.CMD_PTR:
            raise RuntimeError("После JMP ожидался адрес перехода")

        self.pos = pointer_entry.index

    def execute_neg(self):
        """Выполняет унарное отрицание."""
        value = self.resolve_value(self.pop_val())
        self.push_val(-value)

    def execute_jz(self):
        """Выполняет переход, если условие ложно."""
        condition = self.resolve_value(self.pop_val())

        if not isinstance(condition, bool):
            raise RuntimeError("Условие JZ должно иметь тип bool")

        self.pos += 1

        if self.pos >= len(self.entries):
            raise RuntimeError("Отсутствует адрес перехода JZ")

        target = self.entries[self.pos]

        if target.type != EntryType.CMD_PTR:
            raise RuntimeError("После JZ ожидался адрес перехода")

        if not condition:
            self.pos = target.index
        else:
            self.pos += 1

    def execute(self):
        """Запускает выполнение ПОЛИЗа до завершения программы."""

        while self.step():
            pass

    def execute_write(self):
        """Выводит значение переменной или константы."""
        value = self.resolve_value(self.pop_val())
        print(value)

    def execute_read(self):
        """Считывает значение и записывает его в переменную."""
        identifier = self.pop_val()

        if not isinstance(identifier, Identifier):
            raise RuntimeError(
                "На вершине стека отсутствует ссылка на переменную"
            )

        if identifier.is_const:
            raise RuntimeError(
                f"Нельзя изменить константу '{identifier.name}'"
            )

        if self.input_provider is not None:
            value = self.input_provider(identifier)
        else:
            value = input()

        try:
            if identifier.data_type == "int":
                value = int(value)
            elif identifier.data_type == "float":
                value = float(value)
            elif identifier.data_type == "bool":
                if value.lower() not in ("true", "false"):
                    raise ValueError
                value = value.lower() == "true"
            elif identifier.data_type == "string":
                pass
            else:
                raise RuntimeError(
                    f"Неизвестный тип переменной: {identifier.data_type}"
                )
        except ValueError:
            raise RuntimeError(
                f"Введено некорректное значение для типа {identifier.data_type}"
            )

        identifier.value = value
        identifier.initialized = True

    def resolve_value(self, value):
        """Возвращает значение переменной или исходное значение."""
        if isinstance(value, Identifier):
            if not value.initialized:
                raise RuntimeError(
                    f"Переменная '{value.name}' не инициализирована"
                )
            return value.value

        return value


    def _debug_identifier(self, identifier):
        """Преобразует переменную в данные для отладчика."""
        return {
            "name": identifier.name,
            "type": identifier.data_type,
            "value": identifier.value if identifier.initialized else None,
            "initialized": identifier.initialized,
            "is_const": identifier.is_const,
            "scope_id": identifier.scope_id,
            "index": identifier.index,
        }

    def _debug_stack_item(self, item):
        """Преобразует элемент стека в данные для отладчика."""
        if isinstance(item, Identifier):
            return {
                "kind": "variable",
                **self._debug_identifier(item),
            }

        return {
            "kind": "value",
            "value": item,
            "type": type(item).__name__,
        }

    def _get_variables_state(self):
        """Возвращает состояние всех доступных переменных."""
        variables = []

        for bucket in self.identifier_table.buckets:
            current = bucket

            while current is not None:
                identifier = current.identifier

                variables.append(
                    self._debug_identifier(identifier)
                )

                current = current.next

        variables.sort(key=lambda item: item["index"])

        return variables

    def _get_current_entry(self):
        """Возвращает информацию о следующем элементе ПОЛИЗа."""
        if not self.has_next():
            return None

        entry = self.entries[self.pos]

        result = {
            "position": self.pos,
            "type": entry.type.name,
            "line": entry.line,
            "column": entry.column,
        }

        if entry.type == EntryType.VAR:
            identifier = self.identifier_table.get_by_index(
                entry.index
            )
            result["value"] = identifier.name

        elif entry.type == EntryType.CONST:
            result["value"] = self.constant_table.get(
                entry.index
            )

        elif entry.type == EntryType.CMD:
            result["value"] = Command(entry.index).name

        elif entry.type == EntryType.CMD_PTR:
            result["value"] = entry.index

        return result

    def get_state(self):
        """Возвращает текущее состояние виртуальной машины."""
        return {
            "status": (
                "running" if self.has_next() else "finished"
            ),
            "position": self.pos,
            "current_entry": self._get_current_entry(),
            "stack": [
                self._debug_stack_item(item)
                for item in self.stack
            ],
            "variables": self._get_variables_state(),
        }

    def has_next(self) -> bool:
        """Проверяет, остались ли элементы ПОЛИЗа для выполнения."""
        return self.pos < len(self.entries)

    def step(self) -> bool:
        """Выполняет один элемент ПОЛИЗа.

        Возвращает True, если элемент был выполнен.
        Возвращает False, если выполнение программы завершено.
        """

        if not self.has_next():
            return False

        entry = self.entries[self.pos]

        # Помещение переменной в стек.
        if entry.type == EntryType.VAR:
            self.push_elm(entry)
            self.pos += 1
            return True

        # Помещение константы в стек.
        if entry.type == EntryType.CONST:
            self.push_elm(entry)
            self.pos += 1
            return True

        # Адрес перехода не может выполняться самостоятельно.
        if entry.type == EntryType.CMD_PTR:
            raise RuntimeError(
                f"Неожиданный адрес перехода на позиции {self.pos}"
            )

        command = Command(entry.index)

        # Команды перехода самостоятельно изменяют pos.
        if command == Command.JMP:
            self.execute_jmp()
            return True

        if command == Command.JZ:
            self.execute_jz()
            return True

        operations = {
            Command.SET: self.execute_set,
            Command.ADD: self.execute_add,
            Command.SUB: self.execute_sub,
            Command.MUL: self.execute_mul,
            Command.DIV: self.execute_div,
            Command.AND: self.execute_and,
            Command.OR: self.execute_or,
            Command.NOT: self.execute_not,
            Command.CMPE: self.execute_cmpe,
            Command.CMPNE: self.execute_cmpne,
            Command.CMPL: self.execute_cmpl,
            Command.CMPLE: self.execute_cmple,
            Command.CMPG: self.execute_cmpg,
            Command.CMPGE: self.execute_cmpge,
            Command.WRITE: self.execute_write,
            Command.READ: self.execute_read,
            Command.NEG: self.execute_neg,
        }

        operation = operations.get(command)

        if operation is None:
            raise RuntimeError(
                f"Команда {command.name} пока не реализована"
            )

        operation()
        self.pos += 1

        return True