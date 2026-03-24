import pytest

from gauss.errors import AgRuntimeError
from gauss.evaluator import evaluate_program
from gauss.instructions import (
    AddInstruction,
    AgLabel,
    AgLiteral,
    AgProgramState,
    AgToken,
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
    AgProgram,
    SetInstruction,
    SubInstruction,
)


# --- AgProgramState.resolve ---


def test_resolve_literal() -> None:
    state = AgProgramState(0, {}, {})
    assert state.resolve(AgLiteral(42)) == 42


def test_resolve_literal_zero() -> None:
    state = AgProgramState(0, {}, {})
    assert state.resolve(AgLiteral(0)) == 0


def test_resolve_varref() -> None:
    state = AgProgramState(0, {"A": 10}, {})
    assert state.resolve(AgVarRef("A")) == 10


def test_resolve_undefined_variable_raises() -> None:
    state = AgProgramState(0, {}, {})
    with pytest.raises(AgRuntimeError, match="Undefined variable"):
        state.resolve(AgVarRef("A"))


def test_resolve_unknown_token_type_raises() -> None:
    state = AgProgramState(0, {}, {})
    with pytest.raises(AgRuntimeError, match="Cannot resolve"):
        state.resolve(AgToken())


# --- PrintAsciiInstruction ---


def test_print_ascii_literal(capsys: pytest.CaptureFixture[str]) -> None:
    state = AgProgramState(0, {}, {})
    PrintAsciiInstruction(AgLiteral(72)).evaluate(state)
    assert capsys.readouterr().out == "H"


def test_print_ascii_varref(capsys: pytest.CaptureFixture[str]) -> None:
    state = AgProgramState(0, {"A": 65}, {})
    PrintAsciiInstruction(AgVarRef("A")).evaluate(state)
    assert capsys.readouterr().out == "A"


# --- PrintNumInstruction ---


def test_print_num_literal(capsys: pytest.CaptureFixture[str]) -> None:
    state = AgProgramState(0, {}, {})
    PrintNumInstruction(AgLiteral(42)).evaluate(state)
    assert capsys.readouterr().out == "42"


def test_print_num_zero(capsys: pytest.CaptureFixture[str]) -> None:
    state = AgProgramState(0, {}, {})
    PrintNumInstruction(AgLiteral(0)).evaluate(state)
    assert capsys.readouterr().out == "0"


def test_print_num_varref(capsys: pytest.CaptureFixture[str]) -> None:
    state = AgProgramState(0, {"A": 99}, {})
    PrintNumInstruction(AgVarRef("A")).evaluate(state)
    assert capsys.readouterr().out == "99"


def test_print_num_large_number(capsys: pytest.CaptureFixture[str]) -> None:
    state = AgProgramState(0, {}, {})
    PrintNumInstruction(AgLiteral(10**50)).evaluate(state)
    assert capsys.readouterr().out == str(10**50)


# --- SetInstruction ---


def test_set_literal() -> None:
    state = AgProgramState(0, {}, {})
    SetInstruction("A", AgLiteral(5)).evaluate(state)
    assert state.variables["A"] == 5


def test_set_varref() -> None:
    state = AgProgramState(0, {"B": 10}, {})
    SetInstruction("A", AgVarRef("B")).evaluate(state)
    assert state.variables["A"] == 10


def test_set_overwrites_existing() -> None:
    state = AgProgramState(0, {"A": 1}, {})
    SetInstruction("A", AgLiteral(99)).evaluate(state)
    assert state.variables["A"] == 99


# --- AddInstruction ---


def test_add_two_literals() -> None:
    state = AgProgramState(0, {}, {})
    AddInstruction("A", AgLiteral(3), AgLiteral(7)).evaluate(state)
    assert state.variables["A"] == 10


def test_add_literal_and_varref() -> None:
    state = AgProgramState(0, {"B": 5}, {})
    AddInstruction("A", AgVarRef("B"), AgLiteral(3)).evaluate(state)
    assert state.variables["A"] == 8


def test_add_to_self() -> None:
    state = AgProgramState(0, {"A": 4}, {})
    AddInstruction("A", AgVarRef("A"), AgVarRef("A")).evaluate(state)
    assert state.variables["A"] == 8


# --- SubInstruction ---


def test_sub_two_literals() -> None:
    state = AgProgramState(0, {}, {})
    SubInstruction("A", AgLiteral(10), AgLiteral(3)).evaluate(state)
    assert state.variables["A"] == 7


def test_sub_negative_result() -> None:
    state = AgProgramState(0, {}, {})
    SubInstruction("A", AgLiteral(3), AgLiteral(10)).evaluate(state)
    assert state.variables["A"] == -7


# --- MulInstruction ---


def test_mul_two_literals() -> None:
    state = AgProgramState(0, {}, {})
    MulInstruction("A", AgLiteral(4), AgLiteral(5)).evaluate(state)
    assert state.variables["A"] == 20


def test_mul_by_zero() -> None:
    state = AgProgramState(0, {}, {})
    MulInstruction("A", AgLiteral(999), AgLiteral(0)).evaluate(state)
    assert state.variables["A"] == 0


def test_mul_arbitrary_precision() -> None:
    state = AgProgramState(0, {}, {})
    big = 10**100
    MulInstruction("A", AgLiteral(big), AgLiteral(big)).evaluate(state)
    assert state.variables["A"] == big * big


# --- CmpEqInstruction ---


def test_cmp_eq_equal() -> None:
    state = AgProgramState(0, {}, {})
    CmpEqInstruction("A", AgLiteral(5), AgLiteral(5)).evaluate(state)
    assert state.variables["A"] == 1


def test_cmp_eq_not_equal() -> None:
    state = AgProgramState(0, {}, {})
    CmpEqInstruction("A", AgLiteral(5), AgLiteral(3)).evaluate(state)
    assert state.variables["A"] == 0


# --- CmpLtInstruction ---


def test_cmp_lt_less() -> None:
    state = AgProgramState(0, {}, {})
    CmpLtInstruction("A", AgLiteral(3), AgLiteral(5)).evaluate(state)
    assert state.variables["A"] == 1


def test_cmp_lt_equal() -> None:
    state = AgProgramState(0, {}, {})
    CmpLtInstruction("A", AgLiteral(5), AgLiteral(5)).evaluate(state)
    assert state.variables["A"] == 0


def test_cmp_lt_greater() -> None:
    state = AgProgramState(0, {}, {})
    CmpLtInstruction("A", AgLiteral(5), AgLiteral(3)).evaluate(state)
    assert state.variables["A"] == 0


# --- NotInstruction ---


def test_not_zero_is_one() -> None:
    state = AgProgramState(0, {}, {})
    NotInstruction("A", AgLiteral(0)).evaluate(state)
    assert state.variables["A"] == 1


def test_not_one_is_zero() -> None:
    state = AgProgramState(0, {}, {})
    NotInstruction("A", AgLiteral(1)).evaluate(state)
    assert state.variables["A"] == 0


def test_not_nonzero_is_zero() -> None:
    state = AgProgramState(0, {}, {})
    NotInstruction("A", AgLiteral(42)).evaluate(state)
    assert state.variables["A"] == 0


# --- DeclareLabelInstruction ---


def test_declare_label_is_noop() -> None:
    state = AgProgramState(0, {"A": 5}, {})
    DeclareLabelInstruction(AgLabel("BAAB")).evaluate(state)
    assert state.pc == 0
    assert state.variables == {"A": 5}


# --- GotoLabelInstruction ---


def test_goto_sets_pc() -> None:
    state = AgProgramState(5, {}, {"BAAB": 2})
    GotoLabelInstruction(AgLabel("BAAB")).evaluate(state)
    assert state.pc == 1  # 2 - 1, evaluator will +1 to get to 2


# --- GotoIfInstruction ---


def test_goto_if_truthy_jumps() -> None:
    state = AgProgramState(5, {}, {"BAAB": 2})
    GotoIfInstruction(AgLabel("BAAB"), AgLiteral(1)).evaluate(state)
    assert state.pc == 1


def test_goto_if_falsy_does_not_jump() -> None:
    state = AgProgramState(5, {}, {"BAAB": 2})
    GotoIfInstruction(AgLabel("BAAB"), AgLiteral(0)).evaluate(state)
    assert state.pc == 5


def test_goto_if_nonzero_is_truthy() -> None:
    state = AgProgramState(5, {}, {"BAAB": 2})
    GotoIfInstruction(AgLabel("BAAB"), AgLiteral(42)).evaluate(state)
    assert state.pc == 1


# --- evaluate_program: full programs ---


def test_evaluate_empty_program() -> None:
    program = AgProgram([], {})
    evaluate_program(program)  # should not raise


def test_evaluate_print_hello(capsys: pytest.CaptureFixture[str]) -> None:
    program = AgProgram(
        [
            PrintAsciiInstruction(AgLiteral(72)),   # H
            PrintAsciiInstruction(AgLiteral(105)),  # i
            PrintAsciiInstruction(AgLiteral(33)),   # !
        ],
        {},
    )
    evaluate_program(program)
    assert capsys.readouterr().out == "Hi!"


def test_evaluate_set_and_print(capsys: pytest.CaptureFixture[str]) -> None:
    program = AgProgram(
        [
            SetInstruction("A", AgLiteral(65)),
            PrintAsciiInstruction(AgVarRef("A")),
        ],
        {},
    )
    evaluate_program(program)
    assert capsys.readouterr().out == "A"


def test_evaluate_arithmetic(capsys: pytest.CaptureFixture[str]) -> None:
    program = AgProgram(
        [
            SetInstruction("A", AgLiteral(3)),
            SetInstruction("B", AgLiteral(4)),
            AddInstruction("A", AgVarRef("A"), AgVarRef("B")),
            PrintNumInstruction(AgVarRef("A")),
        ],
        {},
    )
    evaluate_program(program)
    assert capsys.readouterr().out == "7"


def test_evaluate_loop_with_goto(capsys: pytest.CaptureFixture[str]) -> None:
    # Print "A" three times using a loop
    program = AgProgram(
        [
            SetInstruction("A", AgLiteral(3)),            # 0: A = 3
            DeclareLabelInstruction(AgLabel("BAAB")),      # 1: label BAAB
            PrintAsciiInstruction(AgLiteral(65)),           # 2: print 'A'
            SubInstruction("A", AgVarRef("A"), AgLiteral(1)),  # 3: A = A - 1
            CmpEqInstruction("B", AgVarRef("A"), AgLiteral(0)),  # 4: B = (A == 0)
            NotInstruction("B", AgVarRef("B")),            # 5: B = !B
            GotoIfInstruction(AgLabel("BAAB"), AgVarRef("B")),  # 6: if B goto BAAB
        ],
        {"BAAB": 1},
    )
    evaluate_program(program)
    assert capsys.readouterr().out == "AAA"


def test_evaluate_unconditional_goto(capsys: pytest.CaptureFixture[str]) -> None:
    # Skip the first print, jump to second
    program = AgProgram(
        [
            GotoLabelInstruction(AgLabel("SKIP")),       # 0: goto SKIP
            PrintAsciiInstruction(AgLiteral(65)),         # 1: print 'A' (skipped)
            DeclareLabelInstruction(AgLabel("SKIP")),     # 2: label SKIP
            PrintAsciiInstruction(AgLiteral(66)),         # 3: print 'B'
        ],
        {"SKIP": 2},
    )
    evaluate_program(program)
    assert capsys.readouterr().out == "B"


def test_evaluate_undefined_variable_raises() -> None:
    program = AgProgram(
        [PrintNumInstruction(AgVarRef("A"))],
        {},
    )
    with pytest.raises(AgRuntimeError, match="Undefined variable"):
        evaluate_program(program)


def test_evaluate_comparison_and_branch(capsys: pytest.CaptureFixture[str]) -> None:
    # If 3 < 5, print "Y", else print "N"
    program = AgProgram(
        [
            CmpLtInstruction("A", AgLiteral(3), AgLiteral(5)),  # 0: A = (3 < 5)
            GotoIfInstruction(AgLabel("YES"), AgVarRef("A")),    # 1: if A goto YES
            PrintAsciiInstruction(AgLiteral(78)),                 # 2: print 'N'
            GotoLabelInstruction(AgLabel("END")),                 # 3: goto END
            DeclareLabelInstruction(AgLabel("YES")),              # 4: label YES
            PrintAsciiInstruction(AgLiteral(89)),                 # 5: print 'Y'
            DeclareLabelInstruction(AgLabel("END")),              # 6: label END
        ],
        {"YES": 4, "END": 6},
    )
    evaluate_program(program)
    assert capsys.readouterr().out == "Y"
