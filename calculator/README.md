# Calculator App

This is a simple calculator application that evaluates mathematical expressions.

## Files:

- `main.py`: This is the entry point of the application. It takes a mathematical expression as a command-line argument, uses the `Calculator` class to evaluate it, and then formats and prints the result.
- `tests.py`: This file contains unit tests for the `Calculator` class, ensuring its correctness for various operations and edge cases.
- `pkg/calculator.py`: This file contains the `Calculator` class, which is responsible for parsing and evaluating mathematical expressions using the shunting-yard algorithm. It supports basic arithmetic operations: addition, subtraction, multiplication, and division.
- `pkg/render.py`: This file provides a utility function `format_json_output` to format the expression and its result into a JSON string for consistent output.