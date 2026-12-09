# Static Code Analyzer

A lightweight static code analysis tool in Python designed to inspect Python source code files and directories for common PEP 8 style issues, syntax anomalies, and code quality violations.

---

## Features & Checks

The analyzer scans Python files line-by-line and inspects Abstract Syntax Trees (AST) to detect issues according to the following error codes:

| Code | Message | Description |
| :--- | :--- | :--- |
| **S001** | Line too long | Line length exceeds 79 characters. |
| **S002** | Indentation is not a multiple of 4 | Indentation spaces are not a multiple of 4. |
| **S003** | Unnecessary semicolon after a statement | Semicolon `;` placed after a Python statement. |
| **S004** | Less than two spaces before inline comments | Inline comments must have at least two preceding spaces. |
| **S005** | TODO found | `TODO` comment detected (case-insensitive). |
| **S006** | More than two blank lines preceding a code line | More than 2 consecutive blank lines before a line of code. |
| **S007** | Too many spaces after constructor name | More than one space following `class` or `def` definitions. |
| **S008** | Class name not in CamelCase | Class names should adhere to `CamelCase`. |
| **S009** | Function name not in snake_case | Function names should adhere to `snake_case`. |
| **S010** | Argument name not in snake_case | Function argument names should adhere to `snake_case`. |
| **S011** | Variable not in snake_case | Variable names assigned in functions/modules should be `snake_case`. |
| **S012** | Default argument value is mutable | Mutable default arguments (e.g. `list`, `dict`, `set`) detected in function signatures. |

---

## Project Structure

- `code_analyzer.py` (`task/analyzer/code_analyzer.py`): The main project implementation containing the `CodeAnalyzer` class and CLI runner.
- Other files and directories (such as `test/`, `junk.py`, and `tokenize_test.py`) are used for testing and development purposes.

---

## Requirements

- Python 3.8+ (standard library only: `argparse`, `ast`, `os`, `re`, `enum`, `typing`).

---

## Usage

You can run the static code analyzer via the command line, passing either a single `.py` file or a directory containing `.py` files.

### Analyzing a Single File

```bash
python task/analyzer/code_analyzer.py path/to/script.py
```

### Analyzing a Directory

```bash
python task/analyzer/code_analyzer.py path/to/project_folder
```

The analyzer will recursively traverse the directory and analyze all `.py` files found.

### Output Format

Errors are reported in the following format:
```
<file_path>: Line <line_number>: <error_code> <message>
```

Example:
```
task/test/test_1.py: Line 1: S001 Line too long
task/test/test_1.py: Line 3: S004 Less than two spaces before inline comments
task/test/test_1.py: Line 6: S008 Class name not in CamelCase
```