# Python Lexical Analyzer
A lexical analyzer designed for tokenizing source code, handling complex control flows, and managing lexical errors

## 🤝 Collaboration
* **Original Implementation:** Rob Fajardo
* **Optimization & Improvements:** Zack Santos
* *My Contributions:* [Mention 1 or 2 specific things to improved like "Refined error handling in `error.txt`" or "Optimized the batch testing script"]

## 🚀 Features
- **Tokenization:** Identifies keywords, operators, and literals
- **Error Handling:** Detects illegal tokens and malformed numbers with line-specific reporting
- **Complexity Support:** Handles nested control flows and multi-line comments
- **Automated Testing:** Includes a suite of test cases (`valid.txt`, `error.txt`, `complex.txt`) to ensure reliability

## 🛠 Project Structure
- `main.py`: Core Lexer implementation
- `tests.py`: Automated behavior verification
- `project_report.md`: Technical documentation of the algorithm and challenges
- `run_tests.bat`: One-click testing for Windows users

## 💻 How to Run
1. Ensure you have **Python 3.8+** installed
2. Clone the repository and navigate to the project folder
3. Run the lexer on a specific file
   ```bash
   python main.py valid.txt