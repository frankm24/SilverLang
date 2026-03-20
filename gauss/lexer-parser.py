import re


class AgToken:
    data: str

    def validate(self) -> bool:
        return bool(re.fullmatch(r"[ab ]*", self.data))


class AgOpcode(AgToken):
    pass


class AgLiteral(AgToken):
    pass


class AgVariable(AgToken):
    pass


class AgLine:
    line_number: int
    tokens: list[AgToken]
