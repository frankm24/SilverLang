from gauss.lexer_parser import AgLine, AgProgram


def evaluate_instruction(instruction: AgLine, state: dict[str, int]) -> None:
    op = instruction.tokens[0]
    match


def evaluate_program(program: AgProgram) -> None:
    state: dict[str, int] = {}
    pc = 0
    while pc < len(program.lines):
        instruction = program.lines[pc]
        evaluate_instruction(instruction, state)
        pc += 1
