
from interpreter import Interpreter
from debugger.debugger import Debugger


def main():
    source = """
    int a;
    int b;

    a = 10;
    b = 20;

    write(a + b);
    """

    debugger = Debugger(Interpreter())

    print("=== Подготовка ===")
    state = debugger.start(source)
    print(state)

    print("\n=== Пошаговое выполнение ===")

    while debugger.is_running():
        state = debugger.step()

        print(f"\nПозиция: {state['position']}")
        print(f"Стек: {state['stack']}")
        print(f"Переменные: {state['variables']}")

    print("\n=== Завершение ===")
    print(debugger.get_state())


if __name__ == "__main__":
    main()
