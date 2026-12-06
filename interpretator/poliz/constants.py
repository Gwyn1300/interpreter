class ConstantTable:

    def __init__(self):
        self.constants = []
        self._indexes = {}

    def add(self, value) -> int:
        """Добавляет константу и возвращает её индекс."""

        key = (type(value), value)

        if key in self._indexes:
            return self._indexes[key]

        index = len(self.constants)

        self.constants.append(value)
        self._indexes[key] = index

        return index

    def get(self, index: int):
        """Возвращает значение константы по индексу."""
        return self.constants[index]

    def __len__(self):
        return len(self.constants)
