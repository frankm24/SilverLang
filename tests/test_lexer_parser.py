import pytest

from gauss.errors import AgSyntaxError
from gauss.instructions import (
    AddInstruction,
    AgLabel,
    AgLiteral,
    AgVarRef,
    CmpEqInstruction,
    CmpLtInstruction,
    DeclareLabelInstruction,
    GotoIfInstruction,
    GotoLabelInstruction,
    MulInstruction,
    NotInstruction,
    PrintAsciiInstruction,
    PrintNumInstruction,
    SetInstruction,
    SubInstruction,
)
from gauss.lexer_parser import number_from_literal, parse_expr, parse_word_lines


# --- number_from_literal ---


def test_number_from_literal_empty_is_zero() -> None:
    assert number_from_literal("") == 0


def test_number_from_literal_a_is_zero() -> None:
    assert number_from_literal("A") == 0


def test_number_from_literal_b_is_one() -> None:
    assert number_from_literal("B") == 1


def test_number_from_literal_ba_is_two() -> None:
    assert number_from_literal("BA") == 2


def test_number_from_literal_bb_is_three() -> None:
    assert number_from_literal("BB") == 3


def test_number_from_literal_bab_is_five() -> None:
    assert number_from_literal("BAB") == 5


def test_number_from_literal_baabaaa_is_72() -> None:
    assert number_from_literal("BAABAAA") == 72


def test_number_from_literal_large_number() -> None:
    # BBBBBBBBB = 511
    assert number_from_literal("BBBBBBBBB") == 511


# --- parse_expr ---


def test_parse_expr_literal_zero() -> None:
    result = parse_expr("A", 1)
    assert isinstance(result, AgLiteral)
    assert result.value == 0


def test_parse_expr_literal_one() -> None:
    result = parse_expr("AB", 1)
    assert isinstance(result, AgLiteral)
    assert result.value == 1


def test_parse_expr_literal_five() -> None:
    result = parse_expr("ABAB", 1)
    assert isinstance(result, AgLiteral)
    assert result.value == 5


def test_parse_expr_literal_72() -> None:
    result = parse_expr("ABAABAAA", 1)
    assert isinstance(result, AgLiteral)
    assert result.value == 72


def test_parse_expr_varref() -> None:
    result = parse_expr("BA", 1)
    assert isinstance(result, AgVarRef)
    assert result.name == "A"


def test_parse_expr_varref_long_name() -> None:
    result = parse_expr("BBAB", 1)
    assert isinstance(result, AgVarRef)
    assert result.name == "BAB"


def test_parse_expr_bare_b_raises() -> None:
    with pytest.raises(AgSyntaxError, match="1"):
        parse_expr("B", 1)


def test_parse_expr_error_includes_line_number() -> None:
    with pytest.raises(AgSyntaxError, match="42"):
        parse_expr("B", 42)


# --- parse_word_lines: print-ascii ---


def test_parse_print_ascii_literal() -> None:
    result = parse_word_lines([["AA", "ABAABAAA"]])
    assert len(result.lines) == 1
    instr = result.lines[0]
    assert isinstance(instr, PrintAsciiInstruction)
    assert isinstance(instr.expr, AgLiteral)
    assert instr.expr.value == 72


def test_parse_print_ascii_varref() -> None:
    result = parse_word_lines([["AA", "BA"]])
    instr = result.lines[0]
    assert isinstance(instr, PrintAsciiInstruction)
    assert isinstance(instr.expr, AgVarRef)
    assert instr.expr.name == "A"


def test_parse_print_ascii_too_few_args() -> None:
    with pytest.raises(AgSyntaxError, match="1 argument"):
        parse_word_lines([["AA"]])


def test_parse_print_ascii_too_many_args() -> None:
    with pytest.raises(AgSyntaxError, match="1 argument"):
        parse_word_lines([["AA", "ABAB", "ABAB"]])


# --- parse_word_lines: print-num ---


def test_parse_print_num_literal() -> None:
    result = parse_word_lines([["AAB", "ABAB"]])
    instr = result.lines[0]
    assert isinstance(instr, PrintNumInstruction)
    assert isinstance(instr.expr, AgLiteral)
    assert instr.expr.value == 5


def test_parse_print_num_too_few_args() -> None:
    with pytest.raises(AgSyntaxError):
        parse_word_lines([["AAB"]])


# --- parse_word_lines: set ---


def test_parse_set() -> None:
    result = parse_word_lines([["AB", "A", "ABAB"]])
    instr = result.lines[0]
    assert isinstance(instr, SetInstruction)
    assert instr.varname == "A"
    assert isinstance(instr.expr, AgLiteral)
    assert instr.expr.value == 5


def test_parse_set_varref_expr() -> None:
    result = parse_word_lines([["AB", "A", "BB"]])
    instr = result.lines[0]
    assert isinstance(instr, SetInstruction)
    assert isinstance(instr.expr, AgVarRef)
    assert instr.expr.name == "B"


def test_parse_set_too_few_args() -> None:
    with pytest.raises(AgSyntaxError, match="2 arguments"):
        parse_word_lines([["AB", "A"]])


def test_parse_set_too_many_args() -> None:
    with pytest.raises(AgSyntaxError, match="2 arguments"):
        parse_word_lines([["AB", "A", "ABAB", "ABAB"]])


# --- parse_word_lines: not ---


def test_parse_not() -> None:
    result = parse_word_lines([["BBB", "A", "BA"]])
    instr = result.lines[0]
    assert isinstance(instr, NotInstruction)
    assert instr.varname == "A"
    assert isinstance(instr.expr, AgVarRef)
    assert instr.expr.name == "A"


def test_parse_not_too_few_args() -> None:
    with pytest.raises(AgSyntaxError):
        parse_word_lines([["BBB", "A"]])


# --- parse_word_lines: add ---


def test_parse_add() -> None:
    result = parse_word_lines([["ABA", "A", "ABAB", "ABB"]])
    instr = result.lines[0]
    assert isinstance(instr, AddInstruction)
    assert instr.varname == "A"
    assert isinstance(instr.expr1, AgLiteral)
    assert instr.expr1.value == 5
    assert isinstance(instr.expr2, AgLiteral)
    assert instr.expr2.value == 3


def test_parse_add_too_few_args() -> None:
    with pytest.raises(AgSyntaxError, match="3 arguments"):
        parse_word_lines([["ABA", "A", "ABAB"]])


def test_parse_add_too_many_args() -> None:
    with pytest.raises(AgSyntaxError, match="3 arguments"):
        parse_word_lines([["ABA", "A", "ABAB", "ABB", "AB"]])


# --- parse_word_lines: sub ---


def test_parse_sub() -> None:
    result = parse_word_lines([["ABB", "A", "ABAB", "AB"]])
    instr = result.lines[0]
    assert isinstance(instr, SubInstruction)
    assert instr.varname == "A"


# --- parse_word_lines: mul ---


def test_parse_mul() -> None:
    result = parse_word_lines([["BAA", "A", "ABB", "ABA"]])
    instr = result.lines[0]
    assert isinstance(instr, MulInstruction)
    assert instr.varname == "A"


# --- parse_word_lines: cmp-eq ---


def test_parse_cmp_eq() -> None:
    result = parse_word_lines([["BAB", "A", "ABAB", "ABAB"]])
    instr = result.lines[0]
    assert isinstance(instr, CmpEqInstruction)
    assert instr.varname == "A"


# --- parse_word_lines: cmp-lt ---


def test_parse_cmp_lt() -> None:
    result = parse_word_lines([["BBA", "A", "AB", "ABA"]])
    instr = result.lines[0]
    assert isinstance(instr, CmpLtInstruction)
    assert instr.varname == "A"


# --- parse_word_lines: label ---


def test_parse_label() -> None:
    result = parse_word_lines([["BB", "BAAB"]])
    instr = result.lines[0]
    assert isinstance(instr, DeclareLabelInstruction)
    assert instr.labelname == AgLabel("BAAB")


def test_parse_label_populates_label_table() -> None:
    result = parse_word_lines([["AA", "ABAB"], ["BB", "BAAB"], ["AA", "ABAB"]])
    assert "BAAB" in result.labels
    assert result.labels["BAAB"] == 1


def test_parse_label_too_few_args() -> None:
    with pytest.raises(AgSyntaxError):
        parse_word_lines([["BB"]])


def test_parse_label_too_many_args() -> None:
    with pytest.raises(AgSyntaxError):
        parse_word_lines([["BB", "A", "B"]])


# --- parse_word_lines: goto ---


def test_parse_goto() -> None:
    result = parse_word_lines([["BA", "BAAB"]])
    instr = result.lines[0]
    assert isinstance(instr, GotoLabelInstruction)
    assert instr.labelname == AgLabel("BAAB")


def test_parse_goto_too_few_args() -> None:
    with pytest.raises(AgSyntaxError):
        parse_word_lines([["BA"]])


# --- parse_word_lines: goto-if ---


def test_parse_goto_if() -> None:
    result = parse_word_lines([["AAA", "BAAB", "BA"]])
    instr = result.lines[0]
    assert isinstance(instr, GotoIfInstruction)
    assert instr.labelname == AgLabel("BAAB")
    assert isinstance(instr.expr, AgVarRef)
    assert instr.expr.name == "A"


def test_parse_goto_if_too_few_args() -> None:
    with pytest.raises(AgSyntaxError):
        parse_word_lines([["AAA", "BAAB"]])


def test_parse_goto_if_too_many_args() -> None:
    with pytest.raises(AgSyntaxError):
        parse_word_lines([["AAA", "BAAB", "BA", "BB"]])


# --- parse_word_lines: invalid opcode ---


def test_parse_invalid_opcode() -> None:
    with pytest.raises(AgSyntaxError, match="Invalid opcode"):
        parse_word_lines([["ABBA", "A"]])


def test_parse_invalid_opcode_reports_line_number() -> None:
    with pytest.raises(AgSyntaxError, match="2"):
        parse_word_lines([["AA", "ABAB"], ["ABBA", "A"]])


# --- parse_word_lines: empty input ---


def test_parse_empty_input() -> None:
    result = parse_word_lines([])
    assert result.lines == []
    assert result.labels == {}


# --- parse_word_lines: multi-line program ---


def test_parse_multi_line_program() -> None:
    lines = [
        ["AB", "A", "ABAB"],
        ["ABA", "A", "BA", "AB"],
        ["AAB", "BA"],
    ]
    result = parse_word_lines(lines)
    assert len(result.lines) == 3
    assert isinstance(result.lines[0], SetInstruction)
    assert isinstance(result.lines[1], AddInstruction)
    assert isinstance(result.lines[2], PrintNumInstruction)
