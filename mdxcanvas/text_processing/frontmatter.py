from pathlib import Path

import yaml


def extract_frontmatter(content: str, path: Path | None = None) -> tuple[dict, int]:
    """Return YAML frontmatter and its line count, including both delimiters.

    The frontmatter must begin on the first line with ``---`` and end on a
    ``---`` or ``...`` line. If no complete block is present, return an empty
    mapping and a line count of zero.
    """
    lines = content.splitlines(keepends=True)
    if not lines:
        return {}, 0

    opening = lines[0].removeprefix("\ufeff").rstrip("\r\n")
    if opening.strip() != "---":
        return {}, 0

    for closing_index in range(1, len(lines)):
        delimiter = lines[closing_index].rstrip("\r\n").strip()
        if delimiter in {"---", "..."}:
            metadata = yaml.safe_load("".join(lines[1:closing_index])) or {}
            if not isinstance(metadata, dict):
                source = f" in {path}" if path else ""
                raise ValueError(f"YAML frontmatter{source} must be a mapping")
            return metadata, closing_index + 1

    return {}, 0
