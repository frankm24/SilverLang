from gauss.errors import AgSyntaxError
from gauss.instructions import (
    AddInstruction,
    AgInstruction,
    AgLabel,
    AgLiteral,
    AgProgram,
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
    SetInstruction,
    SubInstruction,
)

AG_OPCODES = {
    "AA": "print-ascii",
    "AAB": "print-num",
    "AB": "set",
    "ABA": "add",
    "ABB": "sub",
    "BAA": "mul",
    "BAB": "cmp-eq",
    "BBA": "cmp-lt",
    "BBB": "not",
    "BB": "label",
    "BA": "goto",
    "AAA": "goto-if",
}

AG_ARITH_INSTRUCTIONS = {
    "add": AddInstruction,
    "sub": SubInstruction,
    "mul": MulInstruction,
    "cmp-eq": CmpEqInstruction,
    "cmp-lt": CmpLtInstruction,
}


def number_from_literal(literal: str) -> int:
    if not literal:
        return 0
    return int(literal.replace("A", "0").replace("B", "1"), base=2)


def parse_expr(expr: str, line: int) -> AgToken:
    if expr[0] == "A":  # Literal value
        return AgLiteral(number_from_literal(expr[1:]))
    elif not expr[1:]:  # Variable reference, can't have blank name
        raise AgSyntaxError(f"Invalid expression at line {line}: `{expr}`")
    return AgVarRef(expr[1:])


def parse_word_lines(lines: list[list[str]]) -> AgProgram:
    parsed_lines: list[AgInstruction] = []
    labels: dict[str, int] = {}
    for i, line in enumerate(lines, 1):
        opcode_raw = line[0]
        opcode_name = AG_OPCODES.get(opcode_raw)
        match opcode_name:
            case "print-ascii" | "print-num":
                if len(line) != 2:
                    raise AgSyntaxError(
                        f"Expected 1 argument on line {i}, got {len(line) - 1}"
                    )
                cls = (
                    PrintAsciiInstruction
                    if opcode_name == "print-ascii"
                    else PrintNumInstruction
                )
                instruction = cls(parse_expr(line[1], i))
            case "set" | "not":
                if len(line) != 3:
                    raise AgSyntaxError(
                        f"Expected 2 arguments on line {i}, got {len(line) - 1}"
                    )
                cls = SetInstruction if opcode_name == "set" else NotInstruction
                instruction = cls(line[1], parse_expr(line[2], i))
            case "add" | "sub" | "mul" | "cmp-eq" | "cmp-lt":
                if len(line) != 4:
                    raise AgSyntaxError(
                        f"Expected 3 arguments on line {i}, got {len(line) - 1}"
                    )
                cls = AG_ARITH_INSTRUCTIONS[opcode_name]
                instruction = cls(
                    line[1],
                    parse_expr(line[2], i),
                    parse_expr(line[3], i),
                )
            case "label" | "goto":
                if len(line) != 2:
                    raise AgSyntaxError(
                        f"Expected 1 argument on line {i}, got {len(line) - 1}"
                    )
                cls = (
                    DeclareLabelInstruction
                    if opcode_name == "label"
                    else GotoLabelInstruction
                )
                instruction = cls(AgLabel(line[1]))
                if opcode_name == "label":
                    labels[line[1]] = i - 1
            case "goto-if":
                if len(line) != 3:
                    raise AgSyntaxError(
                        f"Expected 2 arguments on line {i}, got {len(line) - 1}"
                    )
                instruction = GotoIfInstruction(
                    AgLabel(line[1]), parse_expr(line[2], i)
                )
            case _:
                raise AgSyntaxError(
                    f"Invalid opcode at line {i}: `{opcode_raw}`"
                )
        parsed_lines.append(instruction)
    return AgProgram(parsed_lines, labels)
