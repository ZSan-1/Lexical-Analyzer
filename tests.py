import main


def collect_tokens(source_file):
    with open(source_file, 'r', encoding='utf-8') as f:
        source = f.read()
    lexer = main.Lexer(source)
    tokens = lexer.tokenize()
    return [ (t.token_type, t.lexeme, t.line) for t in tokens ], lexer.errors


def assert_contains(seq, expected_subset):
    for item in expected_subset:
        if item not in seq:
            raise AssertionError(f"Expected token not found: {item}")


def test_valid():
    tokens, errors = collect_tokens('valid.txt')
    assert not errors, f"Valid input should have no errors, got: {errors}"
    assert_contains(tokens, [
        ('KEYWORD', 'int', 1),
        ('IDENTIFIER', 'myVar', 1),
        ('OPERATOR', '=', 1),
        ('NUMBER', '50', 1),
        ('PUNCTUATION', ';', 1),
        ('KEYWORD', 'return', 6)
    ])


def test_error():
    tokens, errors = collect_tokens('error.txt')
    assert errors, 'error.txt should produce lexical errors'
    assert any('Invalid number literal' in e for e in errors), 'Expected invalid number error'
    assert any('Unexpected character' in e for e in errors), 'Expected unexpected character error'


def test_complex():
    tokens, errors = collect_tokens('complex.txt')
    assert not errors or any('Unterminated block comment' in e for e in errors), 'complex file should be valid except optional unterminated-comment test'
    assert_contains(tokens, [
        ('KEYWORD', 'while', 6),
        ('OPERATOR', '<', 6),
        ('PUNCTUATION', '{', 6),
        ('KEYWORD', 'return', 8)
    ])


def main_test():
    print('Running lexer tests...')
    test_valid()
    test_error()
    test_complex()
    print('All tests passed.')


if __name__ == '__main__':
    main_test()
