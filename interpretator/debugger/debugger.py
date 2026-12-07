
from vm.virtual_machine import VirtualMachine


class Debugger:

    def __init__(self, interpreter, input_provider=None):
        self.interpreter = interpreter
        self.input_provider = input_provider
        self.vm = None
        self.source = None

    def start(self, source: str):
        """Компилирует программу и подготавливает виртуальную машину."""

        self.source = source

        entries = self.interpreter.compile(source)

        self.vm = VirtualMachine(
            entries=entries,
            identifier_table=self.interpreter.identifier_table,
            constant_table=self.interpreter.constant_table,
            input_provider=self.input_provider,
        )

        return self.get_state()

    def step(self):
        """Выполняет одну инструкцию ПОЛИЗа."""

        if self.vm is None:
            raise RuntimeError("Программа ещё не подготовлена")

        executed = self.vm.step()

        return {
            "executed": executed,
            **self.vm.get_state(),
        }

    def continue_execution(self):
        """Выполняет программу до завершения."""

        if self.vm is None:
            raise RuntimeError("Программа ещё не подготовлена")

        while self.vm.has_next():
            self.vm.step()

        return self.get_state()

    def reset(self):
        """Повторно компилирует программу и сбрасывает выполнение."""

        if self.source is None:
            raise RuntimeError("Нет исходного кода для сброса")

        return self.start(self.source)

    def get_state(self):
        """Возвращает текущее состояние отладчика."""

        if self.vm is None:
            return None

        return self.vm.get_state()

    def is_running(self):
        """Проверяет, осталось ли что выполнять."""

        return self.vm is not None and self.vm.has_next()

    def reset(self):
        """Повторно компилирует программу и сбрасывает выполнение."""

        if self.source is None:
            raise RuntimeError("Нет исходного кода для сброса")

        return self.start(self.source)