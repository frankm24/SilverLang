from abc import abstractmethod
from dataclasses import dataclass

from gauss.errors import AgRuntimeError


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


@dataclass()
class AgProgramState:
    pc: int
    variables: dict[str, int]
    labels: dict[str, int]

    def resolve(self, expr: AgToken) -> int:
        if isinstance(expr, AgLiteral):
            return expr.value
        elif isinstance(expr, AgVarRef):
            if expr.name not in self.variables:
                raise AgRuntimeError(f"Undefined variable: {expr.name}")
            return self.variables[expr.name]
        raise AgRuntimeError(f"Cannot resolve: {expr}")


@dataclass(frozen=True)
class AgInstruction:
    @abstractmethod
    def evaluate(self, state: AgProgramState) -> None:
        pass  # pragma: no cover


@dataclass(frozen=True)
class PrintAsciiInstruction(AgInstruction):
    expr: AgToken

    def evaluate(self, state: AgProgramState) -> None:
        value = state.resolve(self.expr)
        print(chr(value), end="")


@dataclass(frozen=True)
class PrintNumInstruction(AgInstruction):
    expr: AgToken

    def evaluate(self, state: AgProgramState) -> None:
        value = state.resolve(self.expr)
        print(value, end="")


@dataclass(frozen=True)
class SetInstruction(AgInstruction):
    varname: str
    expr: AgToken

    def evaluate(self, state: AgProgramState) -> None:
        state.variables[self.varname] = state.resolve(self.expr)


@dataclass(frozen=True)
class AddInstruction(AgInstruction):
    varname: str
    expr1: AgToken
    expr2: AgToken

    def evaluate(self, state: AgProgramState) -> None:
        state.variables[self.varname] = state.resolve(
            self.expr1
        ) + state.resolve(self.expr2)


@dataclass(frozen=True)
class SubInstruction(AgInstruction):
    varname: str
    expr1: AgToken
    expr2: AgToken

    def evaluate(self, state: AgProgramState) -> None:
        state.variables[self.varname] = state.resolve(
            self.expr1
        ) - state.resolve(self.expr2)


@dataclass(frozen=True)
class MulInstruction(AgInstruction):
    varname: str
    expr1: AgToken
    expr2: AgToken

    def evaluate(self, state: AgProgramState) -> None:
        state.variables[self.varname] = state.resolve(
            self.expr1
        ) * state.resolve(self.expr2)


@dataclass(frozen=True)
class CmpEqInstruction(AgInstruction):
    varname: str
    expr1: AgToken
    expr2: AgToken

    def evaluate(self, state: AgProgramState) -> None:
        state.variables[self.varname] = (
            1 if state.resolve(self.expr1) == state.resolve(self.expr2) else 0
        )


@dataclass(frozen=True)
class CmpLtInstruction(AgInstruction):
    varname: str
    expr1: AgToken
    expr2: AgToken

    def evaluate(self, state: AgProgramState) -> None:
        state.variables[self.varname] = (
            1 if state.resolve(self.expr1) < state.resolve(self.expr2) else 0
        )


@dataclass(frozen=True)
class NotInstruction(AgInstruction):
    varname: str
    expr: AgToken

    def evaluate(self, state: AgProgramState) -> None:
        state.variables[self.varname] = (
            1 if state.resolve(self.expr) == 0 else 0
        )


@dataclass(frozen=True)
class DeclareLabelInstruction(AgInstruction):
    labelname: AgLabel

    def evaluate(self, state: AgProgramState) -> None:
        pass


@dataclass(frozen=True)
class GotoLabelInstruction(AgInstruction):
    labelname: AgLabel

    def evaluate(self, state: AgProgramState) -> None:
        state.pc = state.labels[self.labelname.name] - 1


@dataclass(frozen=True)
class GotoIfInstruction(AgInstruction):
    labelname: AgLabel
    expr: AgToken

    def evaluate(self, state: AgProgramState) -> None:
        if state.resolve(self.expr):
            state.pc = state.labels[self.labelname.name] - 1


@dataclass(frozen=True)
class AgProgram:
    lines: list[AgInstruction]
    labels: dict[str, int]
