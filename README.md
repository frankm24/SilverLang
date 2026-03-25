# Silver Lang

**The language of A's and B's.**

Silver Lang is an esoteric, [Turing-complete](#turing-completeness) programming language where all source code is written using only the characters `A` and `B` (plus whitespace as delimiters). Programs are saved with the `.ag` extension and run using the **Gauss** interpreter.

## Language Specification

### Source Format

- Programs consist of lines of `A` and `B` characters separated by whitespace.
- Each line is one statement.
- Blank lines are ignored.
- `A`/`a` and `B`/`b` are valid program characters — case is ignored.
- Spaces separate tokens within a line. Newlines separate statements.

### Types

Silver Lang has two conceptual types, both represented as arbitrary-precision integers at runtime:

- **Number**: Arbitrary-precision integers. Encoded in binary with `A` = 0 and `B` = 1 (big-endian).
- **Boolean**: Integers `0` (false) and `1` (true). Produced by comparison and logic operations.

### Number Encoding

Numbers are written in binary using `A` = 0 and `B` = 1, most significant bit first:

| Silver | Binary | Decimal |
| ------ | ------ | ------- |
| `A`    | 0      | 0       |
| `B`    | 1      | 1       |
| `BA`   | 10     | 2       |
| `BB`   | 11     | 3       |
| `BAA`  | 100    | 4       |
| `BAB`  | 101    | 5       |
| `BBA`  | 110    | 6       |
| `BBB`  | 111    | 7       |
| `BAAA` | 1000   | 8       |

Numbers can be arbitrarily long, supporting arbitrary-precision arithmetic.

### Expressions

Wherever a value is expected, an expression is a single token with a **type tag** as its first character:

- **Literal number** — starts with `A`, remaining characters are the binary value.
    - `A` = literal 0
    - `AB` = literal 1
    - `ABAB` = literal 5 (tag `A`, then `BAB` = 101)
    - `ABAABAAA` = literal 72 (tag `A`, then `BAABAAA` = 1001000)

- **Variable reference** — starts with `B`, remaining characters are the variable name.
    - `BA` = reference to variable named `A`
    - `BBAB` = reference to variable named `BAB`

### Opcodes

Each statement begins with an opcode prefix that determines the operation. Operands follow, separated by spaces.

#### Output

| Opcode | Name        | Syntax       | Description                                      |
| ------ | ----------- | ------------ | ------------------------------------------------ |
| `AA`   | PRINT-ASCII | `AA <expr>`  | Evaluate expr as a number, print as ASCII char   |
| `AAB`  | PRINT-NUM   | `AAB <expr>` | Evaluate expr as a number, print as decimal text |

#### Variables & Arithmetic

| Opcode | Name | Syntax                        | Description              |
| ------ | ---- | ----------------------------- | ------------------------ |
| `AB`   | SET  | `AB <varname> <expr>`         | Assign expr to var       |
| `ABA`  | ADD  | `ABA <varname> <expr> <expr>` | varname = expr1 + expr2  |
| `ABB`  | SUB  | `ABB <varname> <expr> <expr>` | varname = expr1 - expr2  |
| `BAA`  | MUL  | `BAA <varname> <expr> <expr>` | varname = expr1 \* expr2 |

In arithmetic opcodes, `<varname>` is a raw variable name (no type tag).

#### Comparisons & Logic

| Opcode | Name   | Syntax                        | Description                           |
| ------ | ------ | ----------------------------- | ------------------------------------- |
| `BAB`  | CMP-EQ | `BAB <varname> <expr> <expr>` | varname = 1 if expr1 == expr2, else 0 |
| `BBA`  | CMP-LT | `BBA <varname> <expr> <expr>` | varname = 1 if expr1 < expr2, else 0  |
| `BBB`  | NOT    | `BBB <varname> <expr>`        | varname = 1 if expr == 0, else 0      |

#### Control Flow

| Opcode | Name    | Syntax                   | Description                               |
| ------ | ------- | ------------------------ | ----------------------------------------- |
| `BB`   | LABEL   | `BB <labelname>`         | Declare a jump target                     |
| `BA`   | GOTO    | `BA <labelname>`         | Jump to label unconditionally             |
| `AAA`  | GOTO-IF | `AAA <labelname> <expr>` | Jump to label if expr is nonzero (truthy) |

Label names are raw `A`/`B` sequences (no type tag).

### Examples

#### Hello World — print "Hi!"

```
AA ABAABAAA
AA ABBABAAB
AA ABAAAAB
```

Breakdown:

- `AA ABAABAAA` — PRINT, literal 72 (`BAABAAA` = 1001000) = `H`
- `AA ABBABAAB` — PRINT, literal 105 (`BBABAAB` = 1101001) = `i`
- `AA ABAAAAB` — PRINT, literal 33 (`BAAAAB` = 100001) = `!`

#### Loop — print `A` five times

```
AB A ABAB
BB BAAB
AA ABABAAAAB
ABB A BA AB
BAB B BA AA
BBB B BB
AAA BAAB BB
```

Breakdown:

- `AB A ABAB` — SET variable `A` = 5
- `BB BAAB` — LABEL `BAAB` (loop top)
- `AA ABABAAAAB` — PRINT literal 65 (`BAAAAAAB` = 1000001) = `A`
- `ABB A BA AB` — SUB: variable `A` = variable `A` - 1
- `BAB B BA AA` — CMP-EQ: variable `B` = (variable `A` == 0)
- `BBB B BB` — NOT: variable `B` = !variable `B` (true if A is not zero)
- `AAA BAAB BB` — GOTO-IF label `BAAB` if variable `B` is truthy

## Turing Completeness

Silver Lang is Turing complete. This can be proven by showing it can simulate a **Minsky machine** (counter machine), which is a well-known Turing-complete model of computation.

A Minsky machine requires only:

- **Counters** — variables holding non-negative integers
- **Increment** — add 1 to a counter
- **Decrement** — subtract 1 from a counter
- **Branch on zero** — jump to a label if a counter equals zero

Silver Lang provides all of these:

| Minsky operation | Silver Lang equivalent                 |
| ---------------- | -------------------------------------- |
| Counter          | Variable (arbitrary-precision integer) |
| Increment        | `ABA` (ADD with literal 1)             |
| Decrement        | `ABB` (SUB with literal 1)             |
| Branch on zero   | `BAB` (CMP-EQ to 0) + `AAA` (GOTO-IF)  |

### Proof: `minsky.ag`

The program `example/minsky.ag` implements a Minsky machine transfer operation — moving the value of counter `A` into counter `B` one unit at a time:

```
AB A ABAB
AB B A

AA ABAAAAAB
AA ABBBBAB
AAB BA
AA ABABBAA
AA ABAAAAA
AA ABAAAABA
AA ABBBBAB
AAB BB
AA ABABA


BB A
ABB A BA AB
ABA B BB AB

AA ABAAAAAB
AA ABBBBAB
AAB BA
AA ABABBAA
AA ABAAAAA
AA ABAAAABA
AA ABBBBAB
AAB BB
AA ABABA

AAA A BA
```

Output:

```
A=5, B=0
A=4, B=1
A=3, B=2
A=2, B=3
A=1, B=4
A=0, B=5
```

The program sets `A=5` and `B=0`, then loops: decrementing `A`, incrementing `B`, printing both, and branching back if `A` is nonzero. This demonstrates all three Minsky machine primitives, proving Silver Lang is Turing complete.

## Future Improvements

The Gauss interpreter is currently implemented in Python. Python was chosen to accelerate early development — its built-in arbitrary-precision integers made implementing Silver Lang's number type trivial, and its rapid iteration cycle allowed the language design to evolve quickly. However, this means Silver Lang is an interpreted language whose interpreter itself runs on an interpreted runtime, adding a layer of overhead. The improvements below aim to address this and expand the language's capabilities.

### Compilation

A future goal is to move from interpretation to assembly and compilation, producing standalone executables. One path is transpiling Silver Lang to C, which opens up access to mature optimization toolchains (GCC, Clang, LLVM) and the broader ecosystem of C-based performance tools. This would eliminate the Python runtime overhead entirely.

### Functions

Adding a function-like mechanism to support modular programming. This would allow reusable blocks of Silver Lang code, reducing duplication and enabling larger programs to be structured cleanly.

### Nested Data Structures

Introducing a data structure that supports nesting to enable matrix and vector computations. This could eventually be optimized at the hardware level for high-performance numerical work.

### Readable Syntax Mode

The current A/B esoteric syntax will be preserved as one mode of the language. A second, human-readable syntax will be created to make Silver Lang practical for everyday programming. Both modes will compile to the same intermediate representation.
