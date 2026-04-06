import sys

# --- CONFIGURATION / VOCABULARY ---
# Using sets for lightning-fast lookups compared to lists
KEYWORDS = {"if", "else", "while", "int", "float", "return", "true", "false"}
DOUBLE_OPERATORS = {"==", "!=", "<=", ">="}
SINGLE_OPERATORS = {"+", "-", "*", "/", "=", "<", ">"}
PUNCTUATION = {";", ",", "(", ")", "{", "}"}


class Token:
    """
    Data container for valid tokens. Think of this as the 'inventory item' 
    created after mining a valid string of characters.
    """
    def __init__(self, token_type: str, lexeme: str, line: int):
        self.token_type = token_type  # e.g., "KEYWORD"
        self.lexeme = lexeme          # e.g., "int"
        self.line = line              # e.g., 1

    def __str__(self):
        # Formats the output for the required Token Table
        return f"{self.token_type}\t{self.lexeme}\t{self.line}"


class Lexer:
    """
    The main scanner engine using a Buffer-Based architecture.
    It loads the whole file into memory and uses pointers to read it.
    """
    def __init__(self, source: str):
        # Strip Byte Order Mark (BOM) if the text file was saved weirdly
        if source.startswith('\ufeff'):
            source = source[1:]
            
        self.source = source  # The entire file loaded as one big string (The Buffer)
        self.pos = 0          # The current character index we are looking at
        self.line = 1         # Tracks the vertical line number for error reporting
        self.tokens = []      # The "inventory" of valid tokens
        self.errors = []      # The "death log" of invalid characters

    # --- POINTER NAVIGATION METHODS ---
    
    def current(self):
        # Returns the character we are currently standing on
        if self.pos >= len(self.source):
            return None
        return self.source[self.pos]

    def peek(self, offset=1):
        # The "Look-ahead" feature. Looks at the NEXT character without moving the pointer.
        # Vital for distinguishing '=' from '=='
        idx = self.pos + offset
        if idx >= len(self.source):
            return None
        return self.source[idx]

    def advance(self):
        # Moves the pointer forward by one step and returns the character we just stepped off
        curr = self.current()
        self.pos += 1
        return curr

    # --- LOGGING METHODS ---

    def add_token(self, token_type, lexeme):
        # Packages a recognized string into a Token object
        self.tokens.append(Token(token_type, lexeme, self.line))

    def add_error(self, msg, line=None):
        # Logs an error without crashing the program
        if line is None:
            line = self.line
        self.errors.append(f"Lexical Error at Line {line}: {msg}")

    # --- SKIPPING METHODS (Whitespace & Comments) ---

    def skip_whitespace(self):
        # Eats spaces and tabs. Crucially, it counts newlines to keep line numbers accurate.
        while True:
            c = self.current()
            if c is None:
                return
            if c == '\n':
                self.line += 1
                self.advance()
            elif c in ' \t\r':
                self.advance()
            else:
                return # Stop skipping when we hit a real character

    def skip_single_comment(self):
        # Ignores everything until the end of the current line
        while self.current() and self.current() != '\n':
            self.advance()

    def skip_block_comment(self):
        # Ignores everything between /* and */ while still counting newlines inside it
        self.advance()  # skip the '*'
        while self.current() is not None:
            if self.current() == '\n':
                self.line += 1
            if self.current() == '*' and self.peek() == '/':
                self.advance() # consume '*'
                self.advance() # consume '/'
                return
            self.advance()
        self.add_error("Unterminated block comment")

    # --- THE MAIN ROUTER ---

    def tokenize(self):
        # The main loop that reads the file until the end
        while self.current() is not None:
            self.skip_whitespace()
            c = self.current()
            if c is None:
                break # Reached the end of the file

            # GATEKEEPER 1: Identifiers and Keywords
            # Allows letters AND leading underscores (e.g., _myVar)
            if c.isalpha() or c == '_':
                self.tokenize_identifier_or_keyword()
                continue
                
            # GATEKEEPER 2: Numbers
            # Allows digits OR a dot followed by a digit (e.g., .5)
            if c.isdigit() or (c == '.' and self.peek() and self.peek().isdigit()):
                self.tokenize_number()
                continue
                
            # GATEKEEPER 3: Strings
            if c == '"':
                self.tokenize_string()
                continue

            # GATEKEEPER 4: Comments (Look-ahead required)
            if c == '/':
                if self.peek() == '/':
                    self.advance()
                    self.advance()
                    self.skip_single_comment()
                    continue
                if self.peek() == '*':
                    self.advance()
                    self.advance()
                    self.skip_block_comment()
                    continue

            # GATEKEEPER 5: Operators (Math and Logic)
            if c in SINGLE_OPERATORS or c in ('!', '<', '>'):
                self.tokenize_operator()
                continue

            # GATEKEEPER 6: Punctuation (Braces, semicolons)
            if c in PUNCTUATION:
                self.add_token("PUNCTUATION", c)
                self.advance()
                continue

            # If it gets here, it's an illegal character (like @ or $)
            self.add_error(f"Unexpected character '{c}'")
            self.advance()

        return self.tokens

    # --- SPECIFIC TOKEN CRAFTERS ---

    def tokenize_identifier_or_keyword(self):
        start = self.pos
        # Keep reading as long as characters are letters, numbers, or underscores
        while self.current() is not None and (self.current().isalnum() or self.current() == '_'):
            self.advance()
            
        text = self.source[start:self.pos]
        # Check against our config set to see if it's a reserved word
        token_type = "KEYWORD" if text in KEYWORDS else "IDENTIFIER"
        self.add_token(token_type, text)

    def tokenize_number(self):
        start = self.pos
        has_dot = False
        malformed = False

        while self.current() is not None and (self.current().isdigit() or self.current() == '.'):
            if self.current() == '.':
                # Catch double dots (e.g., 10.5.5)
                if has_dot:
                    malformed = True
                    self.advance()
                    continue
                    
                # Ensure a number follows the dot
                if not self.peek() or not self.peek().isdigit():
                    malformed = True
                    self.advance()
                    break
                    
                has_dot = True
                self.advance()
                continue
                
            self.advance()

        lexeme = self.source[start:self.pos]

        # Final safety checks before declaring it a valid number
        if malformed or lexeme.count('.') > 1 or lexeme.endswith('.'):
            self.add_error(f"Invalid number literal '{lexeme}'")
            return

        token_type = "NUMBER"
        self.add_token(token_type, lexeme)

    def tokenize_string(self):
        self.advance()  # Skip the opening quote
        start = self.pos
        
        # Blindly consume everything until the closing quote
        while self.current() is not None and self.current() != '"':
            if self.current() == '\n':
                self.line += 1
            self.advance()
        
        # If we hit the end of the file without closing the quote
        if self.current() is None:
            self.add_error("Unterminated string literal")
            return

        lexeme = self.source[start:self.pos]
        self.advance()  # Skip the closing quote
        self.add_token("STRING", lexeme)

    def tokenize_operator(self):
        c = self.current()
        nxt = self.peek()
        
        # Test the "Greedy Rule" by combining current and next character
        two_char = (c + nxt) if nxt is not None else None

        # Check if it's a double operator like '==' or '<='
        if two_char in DOUBLE_OPERATORS:
            self.add_token("OPERATOR", two_char)
            self.advance() # Consume first char
            self.advance() # Consume second char
            return

        # Special case for exclamation mark (must be '!=')
        if c == '!':
            if nxt == '=':
                self.add_token("OPERATOR", "!=")
                self.advance(); self.advance()
                return
            self.add_error("Unexpected character '!' without following '='")
            self.advance()
            return

        # If it's not a double operator, it must be a single operator like '+' or '='
        if c in SINGLE_OPERATORS:
            self.add_token("OPERATOR", c)
            self.advance()
            return

        self.add_error(f"Unexpected operator start '{c}'")
        self.advance()


# --- CLI AND OUTPUT HANDLING ---

def print_tokens(tokens):
    print("Token Type\tLexeme (Value)\tLine Number")
    for tok in tokens:
        print(f"{tok.token_type}\t{tok.lexeme}\t{tok.line}")

def print_errors(errors):
    if not errors:
        print("\n--- No Lexical Errors Found! ---")
        return

    print(f"\n--- Total Errors Found: {len(errors)} ---")
    for err in errors:
        print(err, file=sys.stderr)

def main():
    # Require the user to pass a file when running the script
    if len(sys.argv) != 2:
        print("Usage: python main.py <sourcefile>")
        return

    sourcefile = sys.argv[1]
    
    # Try to open the file securely
    try:
        with open(sourcefile, 'r', encoding='utf-8') as f:
            source = f.read()
    except FileNotFoundError:
        print(f"Error: file not found: {sourcefile}")
        return

    # Initialize the engine and start scanning
    lexer = Lexer(source)
    tokens = lexer.tokenize()

    # Output the results
    print_tokens(tokens)
    print_errors(lexer.errors)
    print(f"\nScanning complete.")
    print(f"Tokens generated: {len(tokens)}")
    print(f"Errors detected: {len(lexer.errors)}")

if __name__ == '__main__':
    main()