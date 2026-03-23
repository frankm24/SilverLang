from dataclasses import dataclass

from gauss.errors import AgSyntaxError


@dataclass(frozen=True)
class AgToken:
    pass


@dataclass(frozen=True)
class AgOperation(AgToken):
    name: str


@dataclass(frozen=True)
class AgLiteral(AgToken):
    value: int


@dataclass(frozen=True)
class AgVarRef(AgToken):
    name: str


@dataclass(frozen=True)
class AgLabel(AgToken):
    name: str


@dataclass(frozen=True)
class AgLine:
    tokens: list[AgToken]


@dataclass(frozen=True)
class AgProgram:
    lines: list[AgLine]
    label_table: dict[str, int]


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
    parsed_lines: list[AgLine] = []
    labels: dict[str, int] = {}
    for i, line in enumerate(lines, 1):
        parsed_tokens: list[AgToken] = []
        opcode_raw = line[0]
        opcode_name = AG_OPCODES.get(opcode_raw)
        match opcode_name:
            case "print-ascii" | "print-num":
                if len(line) != 2:
                    raise AgSyntaxError(
                        f"Expected 1 argument on line {i}, got {len(line) - 1}"
                    )
                parsed_tokens.append(AgOperation(opcode_name))
                expr = line[1]
                parsed_tokens.append(parse_expr(expr, i))
            case "set" | "not":
                if len(line) != 3:
                    raise AgSyntaxError(
                        f"Expected 2 arguments on line {i}, got {len(line) - 1}"
                    )
                parsed_tokens.append(AgOperation(opcode_name))
                varname = line[1]
                parsed_tokens.append(AgVarRef(varname))
                expr = line[2]
                parsed_tokens.append(parse_expr(expr, i))
            case "add" | "sub" | "mul" | "cmp-eq" | "cmp-lt":
                if len(line) != 4:
                    raise AgSyntaxError(
                        f"Expected 3 arguments on line {i}, got {len(line) - 1}"
                    )
                parsed_tokens.append(AgOperation(opcode_name))
                varname = line[1]
                parsed_tokens.append(AgVarRef(varname))
                expr1 = line[2]
                parsed_tokens.append(parse_expr(expr1, i))
                expr2 = line[3]
                parsed_tokens.append(parse_expr(expr2, i))
            case "label" | "goto":
                if len(line) != 2:
                    raise AgSyntaxError(
                        f"Expected 1 argument on line {i}, got {len(line) - 1}"
                    )
                parsed_tokens.append(AgOperation(opcode_name))
                labelname = line[1]
                parsed_tokens.append(AgLabel(labelname))
                if opcode_name == "label":
                    labels[labelname] = i
            case "goto-if":
                if len(line) != 3:
                    raise AgSyntaxError(
                        f"Expected 2 arguments on line {i}, got {len(line) - 1}"
                    )
                parsed_tokens.append(AgOperation(opcode_name))
                labelname = line[1]
                parsed_tokens.append(AgLabel(labelname))
                expr = line[2]
                parsed_tokens.append(parse_expr(expr, i))
            case _:
                raise AgSyntaxError(
                    f"Invalid opcode at line {i}: `{opcode_raw}`"
                )
        parsed_lines.append(AgLine(parsed_tokens))
    return AgProgram(parsed_lines, labels)
