from pathlib import Path

import pytest

from gauss.errors import AgSyntaxError
from gauss.preproc import only_valid_characters, preproc_source


# --- only_valid_characters ---


def test_valid_characters_all_a() -> None:
    assert only_valid_characters("AAA") is True


def test_valid_characters_all_b() -> None:
    assert only_valid_characters("BBB") is True


def test_valid_characters_mixed() -> None:
    assert only_valid_characters("AB BA AB") is True


def test_valid_characters_empty_string() -> None:
    assert only_valid_characters("") is True


def test_valid_characters_spaces_only() -> None:
    assert only_valid_characters("   ") is True


def test_valid_characters_rejects_lowercase() -> None:
    assert only_valid_characters("ab") is False


def test_valid_characters_rejects_digits() -> None:
    assert only_valid_characters("A1B") is False


def test_valid_characters_rejects_punctuation() -> None:
    assert only_valid_characters("A!B") is False


def test_valid_characters_rejects_other_letters() -> None:
    assert only_valid_characters("ABC") is False


def test_valid_characters_rejects_emoji() -> None:
    assert only_valid_characters("A😀B") is False


# --- preproc_source ---


def test_basic_single_line(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("AA ABAB\n")
    assert preproc_source(file) == [["AA", "ABAB"]]


def test_multiple_lines(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("AA ABAB\nAB A ABAB\n")
    assert preproc_source(file) == [["AA", "ABAB"], ["AB", "A", "ABAB"]]


def test_blank_lines_skipped(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("AA ABAB\n\n\nAB A ABAB\n")
    assert preproc_source(file) == [["AA", "ABAB"], ["AB", "A", "ABAB"]]


def test_whitespace_only_lines_skipped(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("AA ABAB\n   \nAB A ABAB\n")
    assert preproc_source(file) == [["AA", "ABAB"], ["AB", "A", "ABAB"]]


def test_case_insensitive(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("aa abab\n")
    assert preproc_source(file) == [["AA", "ABAB"]]


def test_mixed_case(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("aA AbAb\n")
    assert preproc_source(file) == [["AA", "ABAB"]]


def test_leading_trailing_whitespace_stripped(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("  AA ABAB  \n")
    assert preproc_source(file) == [["AA", "ABAB"]]


def test_multiple_spaces_between_tokens(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("AA    ABAB\n")
    assert preproc_source(file) == [["AA", "ABAB"]]


def test_single_token_line(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("BB\n")
    assert preproc_source(file) == [["BB"]]


def test_empty_file(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("")
    assert preproc_source(file) == []


def test_file_without_trailing_newline(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("AA ABAB")
    assert preproc_source(file) == [["AA", "ABAB"]]


def test_invalid_characters_raises(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("AA ABAB C\n")
    with pytest.raises(AgSyntaxError):
        preproc_source(file)


def test_invalid_digits_raises(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("A1B\n")
    with pytest.raises(AgSyntaxError):
        preproc_source(file)


def test_emoji_raises(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("AA 😀 ABAB\n")
    with pytest.raises(AgSyntaxError):
        preproc_source(file)


def test_error_reports_correct_line_number(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("AA ABAB\nAB A ABAB\nBAD LINE\n")
    with pytest.raises(AgSyntaxError, match="3"):
        preproc_source(file)


def test_invalid_on_first_line(tmp_path: Path) -> None:
    file = tmp_path / "test.ag"
    file.write_text("HELLO\n")
    with pytest.raises(AgSyntaxError, match="1"):
        preproc_source(file)


def test_file_not_found_raises() -> None:
    with pytest.raises(FileNotFoundError):
        preproc_source(Path("/nonexistent/file.ag"))


def test_directory_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        preproc_source(tmp_path)
