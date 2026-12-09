import argparse
import ast
import os
import re
from enum import Enum
from typing import List, Optional, Tuple


class CodeAnalyzer:
    LINE_LENGTH_LIMIT = 79
    INDENTATION_SPACES = 4

    class ErrorCode(Enum):
        TOO_LONG = ("S001", "Line too long")
        INDENTATION = ("S002", "Indentation is not a multiple of 4")
        UNNECESSARY_SEMICOLON = ("S003", "Unnecessary semicolon after a statement")
        SPACES_BEFORE_COMMENT = ("S004", "Less than two spaces before inline comments")
        TODO_FOUND = ("S005", "TODO found")
        BLANK_LINES = ("S006", "More than two blank lines preceding a code line")
        SPACES_AFTER_CONSTRUCTION_NAME = ("S007", "Too many spaces after constructor name")
        CAMEL_CASE = ("S008", "Class name not in CamelCase")
        SNAKE_CASE = ("S009", "Function name not in snake_case")
        ARGUMENT_SNAKE_CASE = ("S010", "Argument name not in snake_case")
        VARIABLE_SNAKE_CASE = ("S011", "Variable not in snake_case")
        DEF_ARGUMENT_MUTABLE = ("S012", "Default argument value is mutable")

        def __init__(self, code: str, message: str) -> None:
            self.code = code
            self.message = message

    def __init__(self) -> None:
        self.blank_lines = 0

    def analyze_code_file(self, code_file_path: str) -> None:
        try:
            code_file = self.get_code_file(code_file_path)
        except IOError:
            print(f"Error: Unable to open file {code_file_path}")
            return

        try:
            abstract_syntax_tree = self.get_abstract_syntax_tree(code_file)
        except SyntaxError:
            print(f"Error: Unable to parse file {code_file_path}")
            return

        line_number = 1
        error_list = []
        self.blank_lines = 0  # explicit reset

        argument_not_in_snake_case_list = self.check_argument_snake_case(abstract_syntax_tree)
        error_list += argument_not_in_snake_case_list
        variable_snake_case_error_list = self.check_variable_snake_case(abstract_syntax_tree)
        error_list += variable_snake_case_error_list
        default_argument_mutable_error_list = self.check_default_argument_mutable(abstract_syntax_tree)
        error_list += default_argument_mutable_error_list

        file_lines = self.get_code_file_lines(code_file)

        for line in file_lines:
            if line_too_long := self.check_line_too_long(line):
                error_list.append((line_too_long, line_number))
            if blank_lines_before_code := self.check_empty_lines_before_code(line):
                error_list.append((blank_lines_before_code, line_number))
            if wrong_indentation := self.check_wrong_indentation(line):
                error_list.append((wrong_indentation, line_number))
            if unnecessary_semicolon := self.check_unnecessary_semicolon(line):
                error_list.append((unnecessary_semicolon, line_number))
            if spaces_before_comment := self.check_spaces_before_comment(line):
                error_list.append((spaces_before_comment, line_number))
            if found_TODO := self.check_found_todo(line):
                error_list.append((found_TODO, line_number))
            if spaces_after_constructor := self.check_spaces_after_constructor(line):
                error_list.append((spaces_after_constructor, line_number))
            if class_name_not_camel_case := self.check_class_name_not_camel_case(line):
                error_list.append((class_name_not_camel_case, line_number))
            if function_name_not_snake_case := self.check_function_name_not_snake_case(line):
                error_list.append((function_name_not_snake_case, line_number))
            line_number += 1

        error_list.sort(key=lambda err: (err[1], err[0].code))
        for error in error_list:
            self.print_error_message(error, code_file_path)

    def get_code_file_lines(self, code_file: str) -> List[str]:
        return code_file.splitlines()

    def get_code_file(self, code_file_path: str) -> str:
        with open(code_file_path, 'r') as code_file:
            return code_file.read()

    def get_abstract_syntax_tree(self, code_file: str) -> ast.Module:
        return ast.parse(code_file)

    def check_line_too_long(self, line: str) -> Optional["CodeAnalyzer.ErrorCode"]:
        if len(line) > self.LINE_LENGTH_LIMIT:
            return self.ErrorCode.TOO_LONG

    def check_wrong_indentation(self, line: str) -> Optional["CodeAnalyzer.ErrorCode"]:
        if line.isspace():
            return None
        whitespace_counter = len(line) - len(line.lstrip())

        if whitespace_counter % self.INDENTATION_SPACES != 0:
            return self.ErrorCode.INDENTATION

    def check_unnecessary_semicolon(self, line: str) -> Optional["CodeAnalyzer.ErrorCode"]:
        # TODO detect comments or strings
        comment_tag = line.find('#')
        if comment_tag != -1:
            line = line[:comment_tag]

        if line.strip().endswith(';'):
            return self.ErrorCode.UNNECESSARY_SEMICOLON

    def check_spaces_before_comment(self, line: str) -> Optional["CodeAnalyzer.ErrorCode"]:
        if line.startswith("#"):
            return None
        comment_tag = re.search(r"\s*#", line)
        if comment_tag and (len(comment_tag.group()) - len(comment_tag.group().lstrip()) < 2):
            return self.ErrorCode.SPACES_BEFORE_COMMENT

    def check_found_todo(self, line: str) -> Optional["CodeAnalyzer.ErrorCode"]:
        todo_tag = re.search(r"\s*#\s*Todo", line, re.IGNORECASE)
        if todo_tag:
            return self.ErrorCode.TODO_FOUND

    def check_empty_lines_before_code(self, line: str) -> Optional["CodeAnalyzer.ErrorCode"]:
        if not line.strip():
            self.blank_lines += 1

        if line.strip():
            if self.blank_lines > 2:
                self.blank_lines = 0
                return self.ErrorCode.BLANK_LINES
            else:
                self.blank_lines = 0

    def check_spaces_after_constructor(self, line: str) -> Optional["CodeAnalyzer.ErrorCode"]:
        spaces_after_construction_tag = re.search(r"(class|def)\s{2}", line)
        if spaces_after_construction_tag:
            return self.ErrorCode.SPACES_AFTER_CONSTRUCTION_NAME

    def check_class_name_not_camel_case(self, line: str) -> Optional["CodeAnalyzer.ErrorCode"]:
        camel_case_tag = re.search(r"class [a-z]", line)
        if camel_case_tag:
            return self.ErrorCode.CAMEL_CASE

    def check_function_name_not_snake_case(self, line: str) -> Optional["CodeAnalyzer.ErrorCode"]:
        snake_case_tag = re.search(r"def [A-Z]", line)
        if snake_case_tag:
            return self.ErrorCode.SNAKE_CASE

    def check_argument_snake_case(self, abstract_syntax_tree: ast.AST) -> List[Tuple["CodeAnalyzer.ErrorCode", int]]:
        argument_snake_case_error = []
        for node in ast.walk(abstract_syntax_tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for arg in node.args.args:
                    if not arg.arg.islower():
                        argument_snake_case_error.append((self.ErrorCode.ARGUMENT_SNAKE_CASE, node.lineno))
        return argument_snake_case_error

    def check_variable_snake_case(self, abstract_syntax_tree: ast.AST) -> List[Tuple["CodeAnalyzer.ErrorCode", int]]:
        variable_snake_case_error = []
        for node in ast.walk(abstract_syntax_tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and not target.id.islower():
                        variable_snake_case_error.append((self.ErrorCode.VARIABLE_SNAKE_CASE, node.lineno))
        return variable_snake_case_error

    def check_default_argument_mutable(self, abstract_syntax_tree: ast.AST) -> List[
        Tuple["CodeAnalyzer.ErrorCode", int]]:
        default_argument_mutable_error = []
        for node in ast.walk(abstract_syntax_tree):
            if isinstance(node, ast.FunctionDef):
                for arg in node.args.defaults:
                    if isinstance(arg, (ast.List, ast.Dict, ast.Set)):
                        default_argument_mutable_error.append((self.ErrorCode.DEF_ARGUMENT_MUTABLE, node.lineno))
        return default_argument_mutable_error

    def print_error_message(self, err: Tuple["CodeAnalyzer.ErrorCode", int], code_file_path: str) -> None:
        error, line_number = err
        if error:
            print(f"{code_file_path}: Line {line_number}: {error.code} {error.message}")


def get_code_files_paths() -> List[str]:
    arg_parser = argparse.ArgumentParser()
    arg_parser.add_argument("file_path", help="Path to the code file")
    args = arg_parser.parse_args()

    file_paths = []
    if os.path.isdir(args.file_path):
        for root, dirs, files in os.walk(args.file_path):
            for file_name in files:
                if file_name.endswith(".py"):
                    file_paths.append(os.path.join(root, file_name))
        return file_paths

    elif os.path.isfile(args.file_path) and args.file_path.endswith(".py"):
        file_paths.append(args.file_path)
        return file_paths

    else:
        arg_parser.error(f"Invalid file or folder path: {args.file_path}")


if __name__ == "__main__":
    analyzer = CodeAnalyzer()
    file_paths = get_code_files_paths()
    for file in file_paths:
        analyzer.analyze_code_file(file)
