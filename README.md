# Silver Lang

**The language of A's and B's.**

Silver Lang is an esoteric, Turing-complete programming language where all source code is written using only the characters `A` and `B` (plus whitespace as delimiters). Programs are saved with the `.ag` extension and run using the **Gauss** interpreter.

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
|--------|--------|---------|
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

| Opcode | Name      | Syntax          | Description                                      |
|--------|-----------|-----------------|--------------------------------------------------|
| `AA`   | PRINT-ASCII | `AA <expr>`   | Evaluate expr as a number, print as ASCII char   |
| `AAB`  | PRINT-NUM | `AAB <expr>`    | Evaluate expr as a number, print as decimal text |

#### Variables & Arithmetic

| Opcode | Name | Syntax                    | Description          |
|--------|------|---------------------------|----------------------|
| `AB`   | SET  | `AB <varname> <expr>`     | Assign expr to var   |
| `ABA`  | ADD  | `ABA <varname> <expr> <expr>` | varname = expr1 + expr2  |
| `ABB`  | SUB  | `ABB <varname> <expr> <expr>` | varname = expr1 - expr2  |
| `BAA`  | MUL  | `BAA <varname> <expr> <expr>` | varname = expr1 * expr2  |

In arithmetic opcodes, `<varname>` is a raw variable name (no type tag).

#### Comparisons & Logic

| Opcode | Name   | Syntax                          | Description                          |
|--------|--------|---------------------------------|--------------------------------------|
| `BAB`  | CMP-EQ | `BAB <varname> <expr> <expr>`   | varname = 1 if expr1 == expr2, else 0    |
| `BBA`  | CMP-LT | `BBA <varname> <expr> <expr>`   | varname = 1 if expr1 < expr2, else 0     |
| `BBB`  | NOT    | `BBB <varname> <expr>`          | varname = 1 if expr == 0, else 0         |

#### Control Flow

| Opcode | Name    | Syntax                 | Description                                |
|--------|---------|------------------------|--------------------------------------------|
| `BB`   | LABEL   | `BB <labelname>`       | Declare a jump target                      |
| `BA`   | GOTO    | `BA <labelname>`       | Jump to label unconditionally              |
| `AAA`  | GOTO-IF | `AAA <labelname> <expr>` | Jump to label if expr is nonzero (truthy)  |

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
