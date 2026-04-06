# Final Project Report: Custom Lexical Analyzer (Lexer)

## 1. Overview
This project implements a custom lexical analyzer for a mini-language using Python and only standard libraries. The lexer reads an input `.txt` source file character-by-character and outputs a token stream with token type, lexeme value, and source line number.

## 2. Supported token categories
- `KEYWORD` : if, else, while, int, float, return
- `IDENTIFIER` : starts with letter, may include letters and digits
- `NUMBER` : integer and floating-point literals
- `OPERATOR` : +, -, *, /, =, ==, !=, <=, >=, <, >
- `PUNCTUATION` : ; , ( ) { }

## 3. Core algorithm
1. Read the entire source text as a string.
2. Maintain index (`pos`) and line counter (`line`).
3. While not at EOF:
   - Skip whitespace (` `, `\t`, `\r`, and `\n` updates line counter).
   - Recognize tokens by current char:
     - letters start identifier/keyword scanning
     - digits start number scanning
     - `+ - * / = ! < >` scan operators, greedily matching 2-char combinations (`==`, `!=`, `<=`, `>=`)
     - punctuation single chars
     - comments: `//` (line) and `/* ... */` (block) are skipped
4. On unrecognized chars, record an error and continue.
5. At the end, output tokens and errors.

## 4. Error handling
- Unexpected characters: `@`, `$`, etc.
- Invalid numbers:
  - multiple dots: `45.6.7`
  - trailing dot: `12.`
  - leading dot: `.5` (treated as invalid per spec needs classically valid format or explicit handling)
- Unterminated block comments are flagged with line number.

## 5. Line tracking
The lexer increments the line count each time it consumes `\n` in whitespace or comments. Each token and error is recorded with the current line number.

## 6. Output format
Console output includes:
- `Token Type\tLexeme (Value)\tLine Number`
- Errors to stderr: `Lexical Error at Line X: ...`

## 7. Test files
- `valid.txt` : passes the lexer with various constructs
- `error.txt` : includes invalid identifiers, malformed numbers, illegal chars
- `complex.txt` : nested flow, comments, and edge cases

## 8. Key challenge
Implementing greedy operator matching (especially ensuring `==` and `!=` are emitted as one token, not two), while keeping the lexer robust with error recovery. The second challenge was cleanly distinguishing valid numeric literals from malformed ones in a simple one-pass scanner.

## 9. How to run
From project root:
- `python main.py valid.txt`
- `python main.py error.txt`
- `python main.py complex.txt`

The `run_tests.bat` script runs all three files automatically.
