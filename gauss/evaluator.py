from gauss.instructions import AgProgram, AgProgramState


def evaluate_program(program: AgProgram) -> None:
    state = AgProgramState(0, {}, program.labels)
    while state.pc < len(program.lines):
        instruction = program.lines[state.pc]
        instruction.evaluate(state)
        state.pc += 1
