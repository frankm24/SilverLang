from pathlib import Path
import re

from gauss.errors import AgSyntaxError


def only_valid_characters(line: str) -> bool:
    return bool(re.fullmatch(r"[AB ]*", line))


def preproc_source(source_path: Path) -> list[list[str]]:
    words_by_line: list[list[str]] = []
    if not source_path.is_file():
        raise FileNotFoundError(f"Path is not a file: `{source_path}`")
    with open(source_path, "r", encoding="utf-8") as file:
        for i, line in enumerate(file, 1):
            formatted_line = line.strip().upper()
            if not formatted_line:
                continue
            if not only_valid_characters(formatted_line):
                raise AgSyntaxError(f"Line contains illegal characters: `{i}`")

            words = formatted_line.split()
            words_by_line.append(words)

    return words_by_line
