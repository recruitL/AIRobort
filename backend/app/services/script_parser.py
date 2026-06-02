from app.schemas import ParsedScript, ScriptTurn


class ScriptParseError(ValueError):
    pass


def parse_script(raw_text: str) -> ParsedScript:
    roles: list[str] = []
    turns: list[ScriptTurn] = []
    index = 0

    for line_number, raw_line in enumerate(raw_text.splitlines(), start=1):
        if not raw_line.strip():
            continue

        if ":" not in raw_line:
            raise ScriptParseError(
                f"Line {line_number} is not in 'Role: text' format."
            )

        role_part, line = raw_line.split(":", 1)
        role = role_part.strip()
        line = line.strip()
        if not role:
            raise ScriptParseError(f"Line {line_number} has an empty role.")

        if role not in roles:
            roles.append(role)

        turns.append(ScriptTurn(index=index, role=role, line=line))
        index += 1

    return ParsedScript(roles=roles, turns=turns)
