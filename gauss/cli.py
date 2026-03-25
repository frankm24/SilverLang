import argparse
import sys
from pathlib import Path

from gauss.errors import AgRuntimeError, AgSyntaxError
from gauss.evaluator import evaluate_program
from gauss.lexer_parser import parse_word_lines
from gauss.preproc import preproc_source


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="gauss",
        description="Gauss interpreter for Silver Lang",
    )
    parser.add_argument("file", type=Path, help="path to a .ag program")
    args = parser.parse_args()

    try:
        words = preproc_source(args.file)
        program = parse_word_lines(words)
        evaluate_program(program)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except AgSyntaxError as e:
        print(f"Syntax error: {e}", file=sys.stderr)
        return 2
    except AgRuntimeError as e:
        print(f"Runtime error: {e}", file=sys.stderr)
        return 3

    return 0
