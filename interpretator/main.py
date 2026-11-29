from lexer.lexer import Lexer


def main():
    source = """
    int x = 10;
    float y = 12.5;
    """

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    for token in tokens:
        print(token)


if __name__ == "__main__":
    main()