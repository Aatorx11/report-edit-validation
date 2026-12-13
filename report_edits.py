"""Validate literal edits against an immutable source and replay them by section."""

from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class Section:
    name: str
    text: str


@dataclass(frozen=True)
class Edit:
    section: str
    before: str
    after: str


class EditError(ValueError):
    """The edit log cannot reproduce the proposed result safely."""


def replay(source: Iterable[Section], edits: Iterable[Edit]) -> tuple[Section, ...]:
    """Return a new report. All edit positions refer to the original source."""
    originals: dict[str, str] = {}
    for section in source:
        if (
            not isinstance(section, Section)
            or not isinstance(section.name, str)
            or not section.name.strip()
            or not isinstance(section.text, str)
        ):
            raise EditError("Invalid source section")
        if section.name in originals:
            raise EditError("Duplicate section name")
        originals[section.name] = section.text
    if not originals:
        raise EditError("Empty source")

    spans: dict[str, list[tuple[int, int, str]]] = {key: [] for key in originals}
    for index, edit in enumerate(edits, start=1):
        # Use the edit index for diagnostics so errors never echo report text.
        if (
            not isinstance(edit, Edit)
            or not isinstance(edit.section, str)
            or not isinstance(edit.before, str)
            or not isinstance(edit.after, str)
            or not edit.before
            or edit.before == edit.after
        ):
            raise EditError(f"Edit {index}: invalid replacement")
        if edit.section not in originals:
            raise EditError(f"Edit {index}: unknown section")

        text = originals[edit.section]
        start = text.find(edit.before)
        if start == -1:
            raise EditError(f"Edit {index}: source phrase missing")
        # Advancing by one catches both matches of 'aa' in 'aaa'.
        if text.find(edit.before, start + 1) != -1:
            raise EditError(f"Edit {index}: ambiguous source phrase")
        spans[edit.section].append((start, start + len(edit.before), edit.after))

    for group in spans.values():
        group.sort()
        for previous, current in zip(group, group[1:]):
            if current[0] < previous[1]:
                raise EditError("Overlapping edits in one section")

    # Assemble once per section. Inserted text never becomes a new target.
    result = []
    for name, text in originals.items():
        cursor = 0
        parts = []
        for start, end, replacement in spans[name]:
            parts.extend((text[cursor:start], replacement))
            cursor = end
        parts.append(text[cursor:])
        result.append(Section(name, "".join(parts)))
    return tuple(result)


def verify(
    source: Iterable[Section], edits: Iterable[Edit], recorded: Iterable[Section]
) -> None:
    """Require exact agreement on section names, order and text, including whitespace."""
    if replay(source, edits) != tuple(recorded):
        raise EditError("Recorded report differs from replay")
