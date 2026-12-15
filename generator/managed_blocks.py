"""Merge marked Starship and Herdr theme blocks into existing TOML."""

import io
import re
import tomllib
import uuid

BEGIN = "# BEGIN GENERATED iris-nocturne"
END = "# END GENERATED iris-nocturne"


def _toml_table_at_end(prefix: str, probe: str) -> tuple[str | int, ...]:
    """Locate a relative assignment at this point, including array-table indices."""
    document = tomllib.loads(prefix + f"{probe} = true\n")

    pending = [((), document)]
    while pending:
        path, value = pending.pop()
        if isinstance(value, dict):
            if probe in value:
                return path
            children = value.items()
        elif isinstance(value, list):
            children = enumerate(value)
        else:
            continue
        pending.extend(((*path, key), child) for key, child in children)
    raise ValueError("END must follow a complete TOML statement")


def replace_block(
    config: str | None, block: str, *, preserve_disabled: bool = False
) -> str:
    """Replace one marked region, preserving the text outside its markers.

    A missing configuration gets a standalone block. With preserve_disabled,
    keep a fully commented Herdr override disabled.
    """
    if config is None:
        config = f"{BEGIN}\n{END}\n"
    lines = list(io.StringIO(config, newline="\n"))
    starts = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == BEGIN]
    ends = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == END]
    if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
        raise ValueError("expected exactly one ordered BEGIN/END theme block")
    start, end = starts[0], ends[0]
    prefix = "".join(lines[: start + 1])
    try:
        tomllib.loads(prefix)
    except tomllib.TOMLDecodeError as error:
        raise ValueError(
            f"BEGIN on line {start + 1} must follow a complete TOML statement: {error}"
        ) from error
    if preserve_disabled:
        body = lines[start + 1 : end]
        disabled = any(
            re.fullmatch(
                r"\s*#\s*\[theme\.custom\]\s*(?:#.*)?", line.rstrip("\r\n")
            )
            for line in body
        )
        if disabled:
            if any(
                line.strip() and not line.lstrip().startswith("#")
                for line in body
            ):
                raise ValueError("theme.custom must be fully commented out")
            block = "".join(
                "# " + line if line.strip() else line
                for line in block.splitlines(keepends=True)
            )
    newline = "\r\n" if lines[start].endswith("\r\n") else "\n"
    replacement = prefix + block.replace("\r\n", "\n").replace("\n", newline)
    following = (line.strip(" \t\r\n") for line in lines[end + 1 :])
    next_statement = next(
        (line for line in following if line and not line.startswith("#")), ""
    )
    if next_statement and not next_statement.startswith("["):
        # A key before the next table header inherits the table active at END.
        probe = uuid.uuid4().hex
        if _toml_table_at_end("".join(lines[:end]), probe) != _toml_table_at_end(
            replacement, probe
        ):
            raise ValueError(
                f"END on line {end + 1} would move the following setting to a "
                "different TOML table. Move the markers after this table's "
                "settings, before the next table header or at end of file."
            )
    result = replacement + "".join(lines[end:])
    tomllib.loads(result)
    return result
